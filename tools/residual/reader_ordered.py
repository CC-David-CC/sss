"""Audit fixed two-read programs, accidental supervision and retained omissions."""

import argparse
import json
from math import isfinite
from pathlib import Path
from random import Random

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_address import SEEDS, tables
from sss.suites.ascii_school.reader_compose import KEYS, Request, program_set, training
from sss.suites.ascii_school.reader_ordered import CELLS, FOLDS, rotation
from .audit_structured_replication import require
from .reader_address import compare
from .reader_compose import CONTROLS, check_score, reduce
from .reader_credit import METRICS, STEPS

MEASURES = METRICS[:5]+["second_overlap", "both_overlap", "repeat", "first", "second",
                        "moved_first", "moved_second", "second_at_four", "first_at_six"]


def schedule(rounds):
    require(1 <= rounds <= len(CELLS), "Invalid rotation")
    return [(s, rotation(s)[i]) for i in range(rounds) for s in SEEDS]


def design(data, seed, fold):
    omitted = FOLDS[fold]
    cases = training(data, False, omitted)
    require(len(cases) == 2304 and all(r.ops != omitted for r in cases), "Bad practice")
    targets = [(r.answer(), *r.trace()) for r in cases]
    rng = Random(seed)
    ids = [i for _ in range(8) for i in rng.sample(range(len(cases)), len(cases))]
    overlaps = []
    for start, stop in zip(STEPS[:-1], STEPS[1:], strict=True):
        totals = [0]*5
        for i in range(start*8, stop*8, 8):
            batch = [targets[j] for j in ids[i:i+8]]
            for j, (y, a, b) in enumerate(batch):
                z, c, d = batch[j-1]
                for k, hit in enumerate((y == z, a == c, b == d, (a, b) == (c, d), a == b)):
                    totals[k] += hit
        overlaps.append([n/(8*(stop-start)) for n in totals])
    return dict(seed=seed, practice=digest([r.inputs() for r in cases]), order=digest(ids),
                tables=digest(data), omitted=list(omitted)), overlaps


def census(data, fold):
    omitted = FOLDS[fold]
    result = {}
    for split, pairs in data.items():
        n = len(pairs)*len(KEYS)
        equal = sum(Request(t, k, (0, 1)).answer() == Request(t, k, (1, 0)).answer()
                    for t, _ in pairs for k in KEYS)
        repeat = {}
        for name, codes in (("omitted", (omitted,)), ("familiar", program_set(False, omitted))):
            repeat[name] = sum(len(set(Request(t, k, ops).trace())) == 1
                               for t, _ in pairs for ops in codes for k in KEYS)
        result[split] = (n, {"equal": equal, "different": n-equal}, repeat)
    return result


def dependency(parts, stages, n):
    require(set(parts) == {"native", "helper"}, "Missing path source")
    for name, counts in parts.items():
        require(set(counts) == {"first_miss", "second_miss", "both"}
                and all(0 <= a["exact"] <= a["n"] for a in counts.values())
                and sum(v["n"] for v in counts.values()) == n
                and sum(v["exact"] for v in counts.values()) == stages[-1]["exact"],
                "Unbound path counts")
        first = stages[1][name][0]
        second = stages[2][name][1]
        require(counts["first_miss"]["n"] == n-first
                and max(0, first+second-n) <= counts["both"]["n"] <= min(first, second),
                "Impossible path")


def check_panel(panel, dimensions, previous):
    base, expected, repeated = dimensions
    require(panel["calls"] == 8*base and set(panel["cells"]) == set(repeated)
            and set(panel["order"]) == set(expected), "Missing stratum")
    for key, n in expected.items():
        v = panel["order"][key]
        require(v["n"] == n and 0 <= v["flips"] <= n
                and 0 <= v["both"] <= (v["flips"] if key == "different" else n-v["flips"]),
                "Invalid order change")
    for key, part in panel["cells"].items():
        n = base*(3 if key == "familiar" else 1)
        controls, stages = part["controls"], part["stages"]
        require(set(part) == {"stages", "controls", "dependency"} | ({"change"} if previous else set())
                and set(controls) == CONTROLS and len(stages) == 4, "Incomplete assessment")
        for s in [*controls.values(), *stages]:
            check_score(s, n, False)
        require(controls["solver"]["strict"] == n, "Oracle failure")
        for s in stages:
            require(all(len(s[k]) == 2 and all(0 <= x <= n for x in s[k]) for k in ("helper", "native"))
                    and len(s["mass"]) == 2 and all(0 <= x <= 1.000001 for x in s["mass"])
                    and s["repeated"]["n"] == repeated[key]
                    and max(0, s["exact"]+repeated[key]-n) <= s["repeated"]["exact"]
                    <= min(repeated[key], s["exact"])
                    and isfinite(s["loss"]) and isfinite(s["margin"]), "Invalid stage")
            for k, item in s["edits"].items():
                require(all(isfinite(item[f]) and item[f] >= 0 for f in ("logits", "state"))
                        and (k in ("order", "alternative") or
                             all(isfinite(item[f]) for f in ("before", "after"))), "Invalid edit")
        dependency(part["dependency"], stages, n)
        if previous:
            old = previous["cells"][key]["stages"][-1]["strict"]
            t = part["change"]
            require(min(t.values()) >= 0 and old == t["retained"]+t["lost"]
                    and stages[-1]["strict"] == t["retained"]+t["gained"]
                    and old+t["gained"] <= n, "Invalid turnover")


def retained(left, right):
    require(len(left) == len(right) == 576 and all(type(x) is int and 0 <= x <= 1 for x in left+right),
            "Invalid omission flags")
    return [sum(left[i]*right[i] for i in range(j, j+12)) for j in range(0, 576, 12)]


def summarize(root, cell):
    run = reduce(root, cell)
    folder = root/cell
    path = folder/"endpoint.pt"
    require(file_sha256(path) == run["sha256"] and path.stat().st_size <= 400_000_000, "Checkpoint drift")
    masks = [json.loads((folder/f"step-{step}.json").read_bytes())["scores"]["validation"]["cells"]
             ["omitted"]["groups"] for step in STEPS[-2:]]
    run["retention"] = retained(*masks)
    return run


def check(run, cell, plan, dimensions):
    cfg, rows = run["design"], run["rows"]
    expected, overlap = plan
    require(cfg["cell"] == cell and cfg["parameters"] == 30451712 and cfg["tokens"] == 1843200
            and cfg["device"] == "cuda" and cfg["initial"] == rows[0]["model"]
            and cfg["metrics"] == MEASURES and cfg["restart"]["split"] == 1 and cfg["restart"]["step"] == 2
            and all(cfg[k] == v for k, v in expected.items())
            and tuple(cfg["steps"]) == tuple(r["step"] for r in rows) == STEPS
            and run["peak"] > 0 and min(run["setup_s"], run["save_s"]) > 0
            and run["elapsed"] <= 3600, "Design drift")
    for pin in (run["sha256"], cfg["restart"]["model"], *(r["model"] for r in rows)):
        require(len(pin) == 64 and len(bytes.fromhex(pin)) == 32, "Bad identity")
    last = None
    for j, row in enumerate(rows):
        v = row["interval"]
        require(set(row["scores"]) == set(dimensions) and row["probe_s"] > 0 and row["train_s"] >= 0
                and row["train_s"]+row["probe_s"] <= row["elapsed"] <= run["elapsed"]
                and (v is None if not j else len(v) == len(MEASURES)
                     and all(isfinite(x) and x >= 0 for x in v)
                     and all(abs(x-y) < 1e-6 for x, y in zip(v[3:8], overlap[j-1], strict=True))
                     and row["train_s"] > last["train_s"] and row["elapsed"] > last["elapsed"]),
                "Invalid interval")
        for split, dim in dimensions.items():
            check_panel(row["scores"][split], dim, last and last["scores"][split])
        last = row
    counts = run["retention"]
    require(len(counts) == 48 and all(type(x) is int and 0 <= x <= 12 for x in counts)
            and sum(counts) == last["scores"]["validation"]["cells"]["omitted"]["change"]["retained"],
            "Wrong omitted retention")


def controls_pass(run):
    return all(20*p["controls"][name]["strict"] <= p["controls"]["solver"]["strict"]
               for row in run["rows"] for panel in row["scores"].values()
               for p in panel["cells"].values() for name in ("blind", "constant", "shifted"))


def audit(runs, fold, rounds):
    data = tables()
    dimensions = census(data, fold)
    plans = {s: design(data, s, fold) for s in SEEDS}
    counts, starts = {}, {}
    for (seed, cell), run in zip(schedule(rounds), runs, strict=True):
        check(run, cell, plans[seed], dimensions)
        d = run["design"]
        counts[seed, cell] = run["retention"]
        require(starts.setdefault(seed, d["initial"]) == d["initial"], "Unmatched start")
    require(len(set(starts.values())) == 3 and len({r["design"]["torch"] for r in runs}) == 1,
            "Unmatched replication")
    paired = {c: [counts[s, c] for s in SEEDS] for c in CELLS if all((s, c) in counts for s in SEEDS)}
    return {a+"both minus "+b: compare(paired[a+"both"], paired[a+b]) for a in ("packet_", "sequence_")
            for b in ("shift", "trace", "answer") if a+"both" in paired and a+b in paired}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--source", type=Path)
    p.add_argument("--fold", choices=FOLDS, required=True)
    p.add_argument("--rounds", type=int, default=len(CELLS))
    args = p.parse_args()
    if args.source:
        runs = [summarize(args.source/args.fold/str(s), c) for s, c in schedule(args.rounds)]
        audit(runs, args.fold, args.rounds)
        with args.path.open("x") as f:
            for r in runs:
                print(json.dumps(r, allow_nan=False, separators=(",", ":")), file=f)
    runs = list(map(json.loads, args.path.read_bytes().splitlines()))
    contrasts = audit(runs, args.fold, args.rounds)
    print(file_sha256(args.path))
    for run in runs:
        d = run["design"]
        print(d["seed"], d["cell"], sum(run["retention"]), round(run["elapsed"], 2), controls_pass(run))
    print(contrasts)


if __name__ == "__main__":
    main()
