"""Check SUSTAIN arms and join their success flags locally without exporting them."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from math import fsum, isfinite
from pathlib import Path
import re

from sss.records import digest
from sss.suites.ascii_school.reader_compose import KEYS, shortcuts, views
from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_signal import FAMILIAR, NATIVE, UPDATE, coincidences
from sss.suites.ascii_school.reader_substeps import panels
from sss.suites.ascii_school.reader_sustain import (
    ANCHOR, ARMS, JOINT, METRICS, OFFSETS, SEEDS, SPLITS, START, WITHDRAW, assigned, source,
)
from .reader_key_verify import EDITS, PROGRAMS, counts, fields
from .reader_prevention import match_anchor
from .reader_prevention_pairs import breakdown
from .reader_signal import check_native, check_pairs, valid_time
from .reader_sustain_join import combine, contrasts, private_file, unpack
from .reader_switch_early import N, ROOT, panel


def pin(value):
    return isinstance(value, str) and re.fullmatch("[a-f0-9]{64}", value)


def controls(data):
    """Deterministic final-answer shortcuts on the same six views."""
    result = {}
    for split in SPLITS:
        result[split] = {}
        for name in PROGRAMS:
            ops = tuple(int(c == "B") for c in name)
            original, strict = Counter(), Counter()
            for table, key in product(data[split][:8], KEYS):
                calls = [shortcuts(r) for r in views(table, key, ops).values()]
                for method in calls[0]:
                    right = [v[method] == v["solver"] for v in calls]
                    original[method] += right[0]
                    strict[method] += all(right)
            require(original["solver"] == strict["solver"] == N, "Solver failed")
            result[split][name] = dict(original=dict(original), strict=dict(strict))
    return result


def interval(events, start, end, arm):
    """Validate individual training measurements before retaining interval summaries."""
    require(len(events) == end-start and start < end and not start < WITHDRAW < end, "Wrong interval")
    extra = end <= WITHDRAW
    series = ("answer", "helper", "norm", "scale") + (("field",) if extra else ())
    for r in events:
        fields(r, (*UPDATE, "field", "scale", "applied"))
        require(r["applied"] is (extra and arm != "sham") and (r["field"] is not None) == extra
                and all(type(r[k]) in (float, int) and isfinite(r[k]) and r[k] >= 0
                        for k in (*UPDATE, *series))
                and r["scale"] == min(1., 1./(r["norm"]+1.e-6)), "Wrong update or clip")
    return dict(start=start, end=end, gradients=len(events)*int(extra),
                applied=sum(r["applied"] for r in events), clipped=sum(r["scale"] < 1 for r in events),
                mean={k: fsum(r[k] for r in events)/len(events) for k in series}, digest=digest(events))


def check_intervals(arm, name, old):
    require(arm["prefix_models"] == old["prefix_models"] and arm["prefix"] == old["updates"][:16],
            "Changed 16-step trajectory")
    require(arm["restart"] == dict(split=START+1, step=START+2, model=old["prefix_models"][1]),
            "Changed split")
    for start, end, r in zip(OFFSETS[:-1], OFFSETS[1:], arm["intervals"], strict=True):
        fields(r, ("start", "end", "gradients", "applied", "clipped", "mean", "digest"))
        n = end-start
        extra = end <= WITHDRAW
        keys = ("answer", "helper", "norm", "scale") + (("field",) if extra else ())
        fields(r["mean"], keys)
        counts(r, ("gradients", "applied", "clipped"), n)
        require((r["start"], r["end"]) == (start, end) and r["gradients"] == n*int(extra)
                and r["applied"] == (r["gradients"] if name != "sham" else 0) and pin(r["digest"])
                and all(type(v) in (float, int) and isfinite(v) and v >= 0 for v in r["mean"].values())
                and 0 < r["mean"]["scale"] <= 1, "Invalid interval")
        if end <= 16:
            require(r == interval(arm["prefix"][start:end], start, end, name), "Edited prefix summary")


def check_answers(native):
    fields(native, PROGRAMS)
    for name, r in native.items():
        fields(r, (*NATIVE, "strict", "edits"))
        check_native({k: r[k] for k in NATIVE})
        counts(r, ("strict",), N)
        fields(r["edits"], EDITS)
        hits = []
        for edit, item in r["edits"].items():
            fields(item, ("both", "flips"))
            counts(item, item, N)
            right, flips = item["both"], item["flips"]
            hits.append(right)
            require(right <= r["exact"] and right <= (N-flips if edit in ("order", "alternative")
                                                        else flips), "Impossible response pair")
            if edit in ("key", "order"):
                require((right, flips) == (r[edit+"_both"], r[edit+"_flips"]), "Wrong native edit")
            else:
                j = int(edit == "second")
                peer = list(name)
                peer[j] = "A" if peer[j] == "B" else "B"
                other = native["".join(peer)]
                require(item == other["edits"][edit] and r["exact"]+other["exact"]-N <= right,
                        "Crossed instruction counts")
        require(sum(hits)-4*r["exact"] <= r["strict"] <= min(r["three"], *hits),
                "Impossible six-view total")


def totals(row, split):
    a = row["scores"][split]["programs"]["BA"]["arms"]
    free = a["self_full"]
    native = row["native"][split]
    return dict(b_returned=free["first"], true_a=a["true"]["both"], path=free["both"],
                strict=free["path_strict"], **{k: native[k]["exact"] for k in PROGRAMS},
                **{k+"_strict": native[k]["strict"] for k in PROGRAMS})


def check_anchor(row, ref):
    trimmed = {p: {k: {m: row["native"][p][k][m] for m in NATIVE} for k in FAMILIAR} for p in SPLITS}
    match_anchor(dict(row, native=trimmed), ref)
    if row["offset"] in (0, 16):
        require(row["scores"] == ref["scores"], "Wrong shared interval")


def check_arm(seed, name, arm, reference, grid):
    fields(arm, ("wave", "restart", "prefix_models", "prefix", "intervals", "rows",
                 "timing", "elapsed", "peak"))
    require(assigned(seed, arm["wave"]) == name, "Wrong wave")
    old = reference["arms"][ANCHOR[name]]
    check_intervals(arm, name, old)
    anchors = {r["offset"]: r for r in old["rows"]}
    fields(arm["timing"], ("setup", "load", "split", "verify"))
    times = list(arm["timing"].values())
    prev = None
    for t, row in zip(OFFSETS, arm["rows"], strict=True):
        fields(row, ("offset", "step", "train_s", "probe_s", "model", "rng", "scores", "native", "fit"))
        require(row["offset"] == t and row["step"] == START+t and pin(row["model"])
                and row["rng"] == anchors[0]["rng"] and
                (valid_time(row["train_s"]) and row["train_s"] > prev["train_s"] if t else
                 row["train_s"] == 0), "Wrong model, clock or RNG")
        times.append(row["probe_s"])
        fields(row["fit"], FAMILIAR)
        counts(row["fit"], FAMILIAR, N)
        fields(row["scores"], SPLITS)
        fields(row["native"], SPLITS)
        for p in SPLITS:
            scores = row["scores"][p]
            panel(scores, p, prev["scores"][p] if prev else None)
            for program in PROGRAMS:
                list(breakdown(scores["programs"], program))
            check_answers(row["native"][p])
            grid[name, p, t] = totals(row, p)
        if t <= 16 or (t == 128 and name == "sham"):
            check_anchor(row, anchors[t])
        prev = row
    times.append(prev["train_s"])
    require(all(map(valid_time, times)) and valid_time(arm["elapsed"])
            and sum(times) <= arm["elapsed"] <= 1800 and type(arm["peak"]) is int and arm["peak"] > 0,
            "Wrong resource accounting")


def history(values):
    require(isinstance(values, list) and 1 <= len(values) <= N and
            all(type(code) is int and 0 <= code < 1 << len(OFFSETS) and type(n) is int and n > 0
                for code, n in values), "Invalid history")
    data = dict(values)
    require(list(data) == sorted(data) and len(data) == len(values) and sum(data.values()) == N,
            "Wrong history population")
    return data


def successes(hist, bits):
    return sum(n for code, n in hist.items() if code & bits == bits)


def check_histories(report, grid):
    by_metric = {}
    for key, r in zip(product(ARMS, SPLITS, METRICS), report["histories"], strict=True):
        a, p, m = key
        fields(r, ("arm", "panel", "metric", "counts"))
        require((r["arm"], r["panel"], r["metric"]) == key, "Unmatched history")
        h = by_metric[key] = history(r["counts"])
        for j, t in enumerate(OFFSETS):
            require(successes(h, 1 << j) == grid[a, p, t][m], "Different history marginal")
            if j and m in ("strict", "path"):
                reading = report["arms"][a]["rows"][j]
                previous = reading["scores"][p]["programs"]["BA"]["arms"]["self_full"]["change"]
                event = "original" if m == "path" else "strict"
                require(successes(h, 3 << (j-1)) == previous[event]["kept"], "Wrong adjacent retention")
    for key, r in zip(product(ARMS, SPLITS, JOINT), report["cohistories"], strict=True):
        a, p, (x, y) = key
        fields(r, ("arm", "panel", "external", "native", "counts"))
        require((r["arm"], r["panel"], r["external"], r["native"]) == (a, p, x, y),
                "Unmatched joint history")
        h = by_metric[a, p, (x, y)] = history(r["counts"])
        for i in range(len(OFFSETS)):
            for j in range(i, len(OFFSETS)):
                bits = ((1 << (j-i+1))-1) << i
                left, right = [successes(by_metric[a, p, m], bits) for m in (x, y)]
                require(left+right-N <= successes(h, bits) <= min(left, right),
                        "Impossible joint run")
    for key, r in zip(product(ARMS, SPLITS, JOINT, OFFSETS), report["joint"], strict=True):
        a, p, (x, y), t = key
        fields(r, ("arm", "panel", "external", "native", "offset", "kept", "lost", "gained"))
        counts(r, ("kept", "lost", "gained"), N)
        kept = successes(by_metric[a, p, (x, y)], 1 << OFFSETS.index(t))
        require((a, p, x, y, t) == tuple(r[k] for k in ("arm", "panel", "external", "native", "offset"))
                and r["kept"] == kept and kept+r["lost"] == grid[a, p, t][x]
                and kept+r["gained"] == grid[a, p, t][y], "Different interface overlap")


def check(report, pins, reference, baseline):
    fields(report, (*pins, "arms", "controls", "pairs", "histories", "joint", "cohistories"))
    require(all(report[k] == v for k, v in pins.items()) and report["controls"] == baseline,
            "Wrong sources or controls")
    fields(report["arms"], ARMS)
    grid = {}
    for name, arm in report["arms"].items():
        check_arm(pins["seed"], name, arm, reference, grid)
        initial = report["arms"]["sham"]["rows"][0]
        require(all(arm["rows"][0][k] == initial[k] for k in ("native", "fit")), "Different initial read")
    check_pairs(report["pairs"], grid, schedule=contrasts)
    check_histories(report, grid)
    return report


def anchor(root, pins):
    data = (root/f"prevention-{pins['seed']}.json").read_bytes()
    require(sha256(data).hexdigest() == pins["prevention"], "Wrong anchor")
    return json.loads(data)


def verify(report, root=ROOT):
    data = panels()
    require(report["seed"] in SEEDS, "Wrong seed")
    pins = source(root, report["seed"], data)[0]
    return check(report, pins, anchor(root, pins), controls(data))


def read_arm(path, pins, reference):
    item = json.loads(path.read_bytes())
    fields(item, ("pins", "name", "arm", "binding"))
    name, arm = item["name"], item["arm"]
    require(item["pins"] == pins and name in ARMS and pin(item["binding"]), "Wrong arm")
    expected = {}
    check_arm(pins["seed"], name, arm, reference, expected)
    raw = private_file(path.with_name("bits"))
    flags = unpack(pins, name, raw, item["binding"])
    for (t, p, m), bits in flags.items():
        require(sum(bits) == expected[name, p, t][m], "Flags do not match public count")
    return name, arm, flags


def join(paths, seed, root=ROOT):
    """One file verifies a wave. Three files produce a public-safe comparison."""
    require(len(paths) in (1, 3), "Expected one arm or a complete set")
    data = panels()
    pins = source(root, seed, data)[0]
    reference = anchor(root, pins)
    arms, grids = {}, {}
    for path in paths:
        name, arm, grid = read_arm(path, pins, reference)
        require(name not in arms, "Repeated arm")
        arms[name], grids[name] = arm, grid
    if len(paths) == 1:
        return dict(seed=seed, name=name, steps=arm["rows"][-1]["step"], elapsed=arm["elapsed"])
    base = controls(data)
    result = dict(**pins, controls=base, arms=arms, **combine(grids))
    return check(result, pins, reference, base)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("seed", type=int, choices=SEEDS)
    cli.add_argument("files", nargs="+", type=Path)
    cli.add_argument("--root", type=Path, default=ROOT)
    cli.add_argument("--public", action="store_true")
    args = cli.parse_args()
    if args.public:
        require(len(args.files) == 1, "Expected one joined aggregate")
        result = verify(json.loads(args.files[0].read_bytes()), args.root)
        require(result["seed"] == args.seed, "Wrong aggregate")
        print(args.seed, len(result["arms"]), len(result["histories"]), len(result["cohistories"]))
    else:
        print(json.dumps(join(args.files, args.seed, args.root), separators=(",", ":"), allow_nan=False))
