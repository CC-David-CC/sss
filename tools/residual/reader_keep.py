"""Check the paired KEEP trajectories against a verified REHEARSE report."""

import argparse
from collections import Counter
from copy import deepcopy
from itertools import product
import json
from math import isfinite
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_rehearse import (
    ARMS, ASSISTED, JOINT, METRICS, OFFSETS, SEEDS, SPLITS, START, WITHDRAW, assigned,
)
from sss.suites.ascii_school.reader_signal import FAMILIAR
from .reader_key_verify import PROGRAMS, counts, fields
from .reader_prevention_pairs import breakdown
from .reader_rehearse import check_assistance, history, interval, successes, verify as original
from .reader_relabel_tables import unique
from .reader_signal import valid_time
from .reader_sustain import check_answers, pin, totals
from .reader_sustain_join import histogram
from .reader_switch_early import N, ROOT, panel

CUT = OFFSETS.index(WITHDRAW)
TIMES = OFFSETS[CUT:]
WIDTH = len(TIMES)
SIDES = ("off", "on")
PLAN = "4576b7581a5321282dd37c46ee40ca44b06cee937aca8ce70af105a073a09764"
GATES = "ba466b5bb55bb6a55f3663a29fd6b5896108ec80ae2fc3ffce614025ae821bcf"


def application(name, side):
    """This controls only the gradient, never the choice of field bank."""
    require(name in ARMS and side in SIDES, "Unknown decision")
    return name if side == "on" else "sham"


def pins(reference):
    return dict(seed=reference["seed"], plan=PLAN, gates=GATES, reference=digest(reference),
                updates=TIMES[-1]-WITHDRAW, examples=49152, tokens=4915200)


def observation(row, *, boundary=False):
    r = {k: v for k, v in row.items() if k not in ("train_s", "probe_s")}
    if boundary:
        r = deepcopy(r)
        for s in r["scores"].values():
            for program in s["programs"].values():
                for a in program["arms"].values():
                    del a["change"]
    return r


def replay(events, start, end, expected):
    """Reconstruct the original interval digest from every composition update."""
    require(all(not r["applied"] and r["field"] is not None for r in events),
            "Replay received a field update")
    projected = [dict(r, field=None) for r in events]
    require(interval(projected, start, end, "sham") == expected, "Changed withdrawal updates")


def check_intervals(branch, action, old):
    models = branch["prefix_models"]
    require(len(models) == len(branch["prefix"]) == 16 and all(map(pin, models))
            and branch["restart"] == dict(split=START+WITHDRAW+1, step=START+WITHDRAW+2,
                                          model=models[1]), "Different split or prefix")
    for a, b, r, prior in zip(TIMES[:-1], TIMES[1:], branch["intervals"],
                              old["intervals"][CUT:], strict=True):
        fields(r, ("start", "end", "gradients", "applied", "clipped", "mean", "digest"))
        fields(r["mean"], ("answer", "helper", "norm", "scale", "field"))
        counts(r, ("gradients", "applied", "clipped"), b-a)
        lo, hi = a-WITHDRAW, b-WITHDRAW
        require((r["start"], r["end"]) == (lo, hi) and r["gradients"] == b-a
                and r["applied"] == (0 if action == "sham" else b-a) and pin(r["digest"])
                and all(type(v) in (float, int) and isfinite(v) and v >= 0 for v in r["mean"].values())
                and 0 < r["mean"]["scale"] <= 1, "Wrong field workload")
        if action == "sham":
            require(prior["clipped"] == r["clipped"] and
                    all(r["mean"][k] == v for k, v in prior["mean"].items()), "Changed replay mean")
        if hi <= 16:
            prefix = branch["prefix"][lo:hi]
            require(r == interval(prefix, lo, hi, action), "Edited prefix")
            if action == "sham":
                replay(prefix, a, b, prior)


def check_branch(branch, action, old):
    fields(branch, ("restart", "prefix", "prefix_models", "intervals", "rows", "verified_final",
                    "restore_s", "split_s", "verify_s", "elapsed"))
    require(branch["verified_final"] == (old["snapshots"][-1]["sha256"] if action == "sham" else None),
            "Wrong replay endpoint")
    check_intervals(branch, action, old)
    times = [branch[k] for k in ("restore_s", "split_s", "verify_s")]
    prev = None
    for t, r, ref in zip(TIMES, branch["rows"], old["rows"][CUT:], strict=True):
        fields(r, ("offset", "step", "train_s", "probe_s", "model", "rng", "scores",
                   "native", "fit", "assisted"))
        require(r["offset"] == t and r["step"] == START+t and r["rng"] == ref["rng"]
                and pin(r["model"]), "Wrong clock, RNG or model")
        if t == WITHDRAW or action == "sham":
            require(observation(r) == observation(ref, boundary=t == WITHDRAW), "Replay diverged")
        if prev is None:
            require(r["train_s"] == 0, "Wrong boundary time")
        else:
            require(valid_time(r["train_s"]) and r["train_s"] > prev["train_s"], "Nonmonotone time")
            if t-WITHDRAW <= 16:
                require(r["model"] == branch["prefix_models"][t-WITHDRAW-1], "Wrong prefix model")
        fields(r["fit"], FAMILIAR)
        counts(r["fit"], FAMILIAR, N)
        fields(r["native"], SPLITS)
        fields(r["scores"], SPLITS)
        for p in SPLITS:
            scores = r["scores"][p]
            panel(scores, p, prev["scores"][p] if prev else None)
            for program in PROGRAMS:
                list(breakdown(scores["programs"], program))
            check_answers(r["native"][p])
        check_assistance(r)
        times.append(r["probe_s"])
        prev = r
    times.append(prev["train_s"])
    require(all(map(valid_time, times)) and valid_time(branch["elapsed"])
            and sum(times) <= branch["elapsed"], "Invalid branch time")


def check_pair(name, pair, reference):
    fields(pair, (*SIDES, "wave", "field", "parent", "setup_s", "elapsed", "peak"))
    old = reference["arms"][name]
    require(tuple(s["offset"] for s in old["snapshots"]) == ASSISTED
            and pair["parent"] == old["snapshots"][0]["sha256"]
            and assigned(reference["seed"], pair["wave"]) == name
            and pair["wave"] == old["wave"]
            and pair["field"] == reference["fields"]["swap" if name == "swap" else "target"],
            "Changed source, rotation or field bank")
    for side in SIDES:
        check_branch(pair[side], application(name, side), old)
    if name == "sham":
        for k in ("prefix", "prefix_models", "restart", "intervals"):
            require(pair["off"][k] == pair["on"][k], "Sham training diverged")
    require(type(pair["peak"]) is int and pair["peak"] > 0 and valid_time(pair["setup_s"])
            and valid_time(pair["elapsed"])
            and pair["setup_s"]+sum(pair[s]["elapsed"] for s in SIDES) <= pair["elapsed"],
            "Invalid pair accounting")


def histories(name, grids):
    """Reduce in table/key order within one reader. No row identifiers leave the host."""
    result = dict(histories=[], cohistories=[])
    fields(grids, SIDES)
    for p in SPLITS:
        lines = {m: [grids[s][t, p, m] for s, t in product(SIDES, TIMES)] for m in METRICS}
        for m, vectors in lines.items():
            require(all(type(v) is bytes and len(v) == N and set(v) <= {0, 1} for v in vectors),
                    "Bad start flags")
            require(vectors[0] == vectors[WIDTH] and
                    (name != "sham" or vectors[:WIDTH] == vectors[WIDTH:]), "Unmatched starts")
            result["histories"].append(dict(arm=name, panel=p, metric=m, counts=histogram(vectors)))
        for i in range(2*WIDTH):
            b, a, path, strict = (lines[k][i] for k in ("b_returned", "true_a", "path", "strict"))
            require(all(x & y == z >= q for x, y, z, q in zip(b, a, path, strict, strict=True)),
                    "Inconsistent caller flags")
            for prog in PROGRAMS:
                require(all(x >= y for x, y in zip(lines[prog][i], lines[prog+"_strict"][i], strict=True)),
                        "Unaligned native answers")
        for x, y in JOINT:
            both = [bytes(a & b for a, b in zip(left, right, strict=True))
                    for left, right in zip(lines[x], lines[y], strict=True)]
            result["cohistories"].append(dict(arm=name, panel=p, external=x, native=y,
                                              counts=histogram(both)))
    return result


def paired(counts, prior, sham):
    h = history(counts)
    expected, observed = Counter(), Counter()
    for code, n in history(prior).items():
        expected[code >> CUT] += n
    for code, n in h.items():
        hi, lo = divmod(code, 1 << WIDTH)
        require(hi < 1 << WIDTH and (hi & 1) == (lo & 1)
                and (not sham or lo == hi), "Unmatched paired starts")
        observed[lo] += n
    require(expected == observed, "Different withdrawal histories")
    return h


def check_histories(report, reference, names=ARMS):
    grid = {}
    for table, labels in (("histories", ("metric",)), ("cohistories", ("external", "native"))):
        old = [r for r in reference[table] if r["arm"] in names]
        for r, ref in zip(report[table], old, strict=True):
            fields(r, ("arm", "panel", *labels, "counts"))
            require(all(r[k] == ref[k] for k in ("arm", "panel", *labels)), "Crossed histories")
            a, p = r["arm"], r["panel"]
            h = paired(r["counts"], ref["counts"], a == "sham")
            if table == "histories":
                m = r["metric"]
                grid[a, p, m] = h
                for i, side in enumerate(SIDES):
                    for j, row in enumerate(report["arms"][a][side]["rows"]):
                        bit = 1 << (i*WIDTH+j)
                        require(successes(h, bit) == totals(row, p)[m], "Wrong history count")
                        if j and m in ("strict", "path"):
                            changes = row["scores"][p]["programs"]["BA"]["arms"]["self_full"]["change"]
                            label = "original" if m == "path" else "strict"
                            require(successes(h, bit | bit >> 1) == changes[label]["kept"],
                                    "Wrong adjacent retention")
            else:
                x, y = (grid[a, p, r[k]] for k in labels)
                for i in range(2*WIDTH):
                    for j in range(i, 2*WIDTH):
                        bits = ((1 << (j-i+1))-1) << i
                        left, right = successes(x, bits), successes(y, bits)
                        require(left+right-N <= successes(h, bits) <= min(left, right),
                                "Impossible joint retention")


def verify(report, reference):
    """Reference is the independently verified aggregate for this seed."""
    fixed = pins(reference)
    fields(report, (*fixed, "arms", "histories", "cohistories"))
    require(all(report[k] == v for k, v in fixed.items()), "Wrong KEEP design")
    fields(report["arms"], ARMS)
    for name in ARMS:
        check_pair(name, report["arms"][name], reference)
    check_histories(report, reference)
    return report


def join(parts, reference):
    arms = {}
    for r in parts:
        fields(r, ("name", "pair", "histories", "cohistories", "reference"))
        name = r["name"]
        require(name in ARMS and name not in arms and r["reference"] == digest(reference),
                "Duplicate or unrelated pair")
        arms[name] = r
    fields(arms, ARMS)
    data = {k: [line for a in ARMS for line in arms[a][k]] for k in ("histories", "cohistories")}
    return verify(dict(**pins(reference), arms={a: arms[a]["pair"] for a in ARMS}, **data), reference)


def read(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("seed", type=int, choices=SEEDS)
    cli.add_argument("files", nargs="+", type=Path)
    cli.add_argument("--root", type=Path, default=ROOT)
    cli.add_argument("--public", action="store_true")
    args = cli.parse_args()
    baseline = original(read(args.root/f"rehearse-{args.seed}.json"), args.root)
    require(baseline["seed"] == args.seed, "Wrong baseline")
    if args.public:
        require(len(args.files) == 1, "Expected a single report")
        verify(read(args.files[0]), baseline)
        print("Verified KEEP", args.seed)
    else:
        print(json.dumps(join([read(p) for p in args.files], baseline),
                         separators=(",", ":"), allow_nan=False))
