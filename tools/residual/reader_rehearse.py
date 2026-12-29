"""Reconstruct REHEARSE inputs and check all native and assisted comparisons."""

import argparse
from itertools import product
import json
from math import fsum, isfinite
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_signal import FAMILIAR, UPDATE
from sss.suites.ascii_school.reader_substeps import panels
from sss.suites.ascii_school.reader_rehearse import (
    ASSISTED, ARMS, JOINT, METRICS, OFFSETS, SEEDS, SPLITS, START, WITHDRAW, assigned, source,
)
from .reader_key_verify import EDITS, PROGRAMS, counts, fields
from .reader_sustain import anchor, check_anchor, check_answers, controls, pin, totals
from .reader_prevention_pairs import breakdown
from .reader_signal import check_pairs, valid_time
from .reader_rehearse_join import combine, contrasts, private_file, unpack
from .reader_switch_early import N, ROOT, panel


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


def check_intervals(arm, name):
    models = arm["prefix_models"]
    require(len(models) == len(arm["prefix"]) == 16 and all(map(pin, models)), "Bad update prefix")
    require(arm["restart"] == dict(split=START+1, step=START+2, model=models[1]), "Changed split")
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


def check_assistance(row):
    assisted = row["assisted"]
    fields(assisted, SPLITS if row["offset"] in ASSISTED else ())
    for split, score in assisted.items():
        base = row["native"][split]["BA"]
        fields(score, ("direct_rows_and_exact", "to_ab"))
        counts(score, ("direct_rows_and_exact",), N)
        require(base["joint"]+base["exact"]-N <= score["direct_rows_and_exact"]
                <= min(base["joint"], base["exact"]), "Impossible direct intersection")
        ab = score["to_ab"]
        names = ("exact", "strict", "first", "second", "both_rows", "rows_and_exact")
        fields(ab, (*names, "edits", "paired"))
        counts(ab, names, N)
        for a, b, c in (("first", "second", "both_rows"), ("both_rows", "exact", "rows_and_exact")):
            require(ab[a]+ab[b]-N <= ab[c] <= min(ab[a], ab[b]), "Impossible assisted intersection")
        fields(ab["edits"], EDITS)
        hits = []
        for edit, r in ab["edits"].items():
            fields(r, ("both", "flips"))
            counts(r, r, N)
            bound = N-r["flips"] if edit in ("order", "alternative") else r["flips"]
            require(r["both"] <= min(bound, ab["exact"]), "Impossible assisted edit")
            hits.append(r["both"])
        require(sum(hits)-4*ab["exact"] <= ab["strict"] <= min(hits), "Impossible strict group")
        fields(ab["paired"], ("exact", "strict"))
        for m, r in ab["paired"].items():
            fields(r, ("kept", "lost", "gained"))
            counts(r, r, N)
            require(r["kept"]+r["lost"] == base[m] and r["kept"]+r["gained"] == ab[m]
                    and sum(r.values()) <= N, "Wrong assisted changes")
        require(ab["paired"]["strict"]["kept"] <= ab["paired"]["exact"]["kept"],
                "Unmatched strict successes")


def saved(arm):
    rows = {r["offset"]: r for r in arm["rows"]}
    times = []
    cuts = arm["snapshots"]
    require(tuple(r["offset"] for r in cuts) in (ASSISTED, ASSISTED[-1:]), "Missing checkpoint")
    for r in cuts:
        fields(r, ("offset", "size", "model", "sha256", "seconds"))
        require(r["model"] == rows[r["offset"]]["model"] and pin(r["sha256"])
                and type(r["size"]) is int and 365000000 < r["size"] < 370000000, "Invalid snapshot")
        times.append(r["seconds"])
    return times


def check_arm(pins, name, arm, reference, grid):
    seed = pins["seed"]
    fields(arm, ("wave", "restart", "prefix_models", "prefix", "intervals", "rows",
                 "timing", "elapsed", "peak", "snapshots"))
    require(assigned(seed, arm["wave"]) == name, "Wrong wave")
    old = reference["arms"]["sham"]
    check_intervals(arm, name)
    anchors = {r["offset"]: r for r in old["rows"]}
    fields(arm["timing"], ("setup", "load", "split", "verify"))
    times = list(arm["timing"].values())+saved(arm)
    prev = None
    for t, row in zip(OFFSETS, arm["rows"], strict=True):
        fields(row, ("offset", "step", "train_s", "probe_s", "model", "rng", "scores", "native", "fit", "assisted"))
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
        check_assistance(row)
        if not t:
            check_anchor(row, anchors[0])
        elif t <= 16:
            require(row["model"] == arm["prefix_models"][t-1], "Wrong prefix model")
        if name == "sham" and str(t) in pins["switch"]:
            require(row["model"] == pins["switch"][str(t)], "Sham diverged from SWITCH")
        prev = row
    times.append(prev["train_s"])
    require(all(map(valid_time, times)) and valid_time(arm["elapsed"])
            and sum(times) <= arm["elapsed"] <= 8100 and type(arm["peak"]) is int and arm["peak"] > 0,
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
        check_arm(pins, name, arm, reference, grid)
        initial = report["arms"]["sham"]["rows"][0]
        require(all(arm["rows"][0][k] == initial[k] for k in ("native", "fit")), "Different initial read")
    require(len({tuple(r["offset"] for r in a["snapshots"]) for a in report["arms"].values()}) == 1,
            "Different checkpoint schedules")
    check_pairs(report["pairs"], grid, schedule=contrasts)
    check_histories(report, grid)
    return report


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
    check_arm(pins, name, arm, reference, expected)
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
