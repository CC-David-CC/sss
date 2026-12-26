"""Paired single-operation screen. Retain table counts, never answer masks."""

import argparse
import json
from math import isfinite
from pathlib import Path
from random import Random

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_compose import tables, training
from .audit_structured_replication import require
from .reader_compose import CONTROLS, check_score, reduce

SEED = 7611
STEPS = (0, 96, 288, 576, 1152, 1728, 2304)
SIGNALS = ("baseline", "route", "route_shift", "early", "early_shift", "later", "later_shift")
METRICS = ["answer", "helper", "gradient", "answer_overlap", "row_overlap",
           "early", "early_shift", "later", "later_shift", "route", "route_shift"]
ARCHES = ("packet", "sequence")
BLOCKS = dict(baseline=1, route=3, early=5, later=7)


def design():
    """Independently count accidental shifted-label matches by interval."""
    return practice_design(tables(), SEED)


def practice_design(data, seed):
    cases = training(data, True)
    require(len(cases) == 1536, "Wrong practice census")
    targets = [(case.answer(), case.trace()[0]) for case in cases]
    rng = Random(seed)
    order = [i for _ in range(12) for i in rng.sample(range(len(cases)), len(cases))]
    overlaps = []
    for start, stop in zip(STEPS[:-1], STEPS[1:], strict=True):
        same = [0, 0]
        for i in range(start*8, stop*8, 8):
            batch = [targets[j] for j in order[i:i+8]]
            for j, values in enumerate(batch):
                for k in range(2):
                    same[k] += values[k] == batch[j-1][k]
        overlaps.append([x/(8*(stop-start)) for x in same])
    return dict(practice=digest([r.inputs() for r in cases]), order=digest(order),
                tables=digest(data)), overlaps


def retained(first, second):
    require(len(first) == len(second) == 1152 and all(type(x) is int and x in (0, 1)
            for x in first+second), "Invalid validation flags")
    # prepare() nests table, program, key in that order. Keep all 24 together.
    return [sum(first[j]*second[j] for j in range(i, i+24)) for i in range(0, 1152, 24)]


def summarize(root, cell):
    folder = root/cell
    run = reduce(root, cell)
    require(file_sha256(folder/"endpoint.pt") == run["sha256"], "Checkpoint drift")
    flags = [json.loads((folder/f"step-{step}.json").read_bytes())["scores"]
             ["validation"]["cells"]["familiar"]["groups"] for step in STEPS[-2:]]
    run["retention"] = retained(*flags)
    return run


def contrast(left, right):
    for counts in (left, right):
        require(len(counts) == 48 and all(type(n) is int and 0 <= n <= 24 for n in counts),
                "Invalid table count")
    diff = [a-b for a, b in zip(left, right, strict=True)]
    rng = Random(SEED)
    samples = sorted(sum(rng.choices(diff, k=48)) for _ in range(2000))
    return dict(delta=sum(diff), low=samples[49], high=samples[1949])


def check_panel(panel, n, previous):
    require(set(panel) == {"calls", "cells"} and panel["calls"] == 2*n
            and set(panel["cells"]) == {"familiar"}, "Wrong census")
    v = panel["cells"]["familiar"]
    require(set(v) == {"stages", "controls"} | ({"change"} if previous else set())
            and set(v["controls"]) == CONTROLS and len(v["stages"]) == 4, "Bad panel")
    for score in (*v["controls"].values(), *v["stages"]):
        check_score(score, n, True)
    for stage in v["stages"]:
        for key in ("helper", "native", "mass"):
            a, b = stage[key]
            require(a == b and 0 <= a <= (1.000001 if key == "mass" else n), "Bad location")
        require(stage["repeated"] == dict(n=0, exact=0) and isfinite(stage["loss"])
                and isfinite(stage["margin"]), "Bad one-call probe")
        for key, edit in stage["edits"].items():
            require(all(isfinite(edit[k]) and edit[k] >= 0 for k in ("state", "logits"))
                    and (key in ("order", "alternative") or
                         all(isfinite(edit[k]) for k in ("before", "after"))), "Bad edit")
    controls = v["controls"]
    require(controls["solver"]["strict"] == n and all(controls[k]["strict"] == 0
            for k in ("blind", "constant", "identity")), "Invalid positive or negative")
    if previous:
        old = previous["cells"]["familiar"]["stages"][-1]["strict"]
        change = v["change"]
        require(min(change.values()) >= 0 and old == change["retained"]+change["lost"]
                and v["stages"][-1]["strict"] == change["retained"]+change["gained"]
                and old+change["gained"] <= n, "Invalid change")


def check(run, cell, reference, overlaps):
    check_run(run, cell, reference, overlaps, SEED, METRICS)


def check_run(run, cell, reference, overlaps, seed, expected_metrics, *, readings=STEPS):
    d, rows = run["design"], run["rows"]
    require(d["cell"] == cell and d["seed"] == seed and d["device"] == "cuda"
            and d["parameters"] == 30451712 and d["tokens"] == 800*readings[-1]
            and d["metrics"] == expected_metrics
            and d["initial"] == rows[0]["model"] and all(d[k] == v for k, v in reference.items())
            and tuple(d["steps"]) == tuple(r["step"] for r in rows) == readings
            and d["restart"]["split"] == 1 and d["restart"]["step"] == 2
            and run["peak"] > 0 and min(run["setup_s"], run["save_s"]) > 0, "Design drift")
    for pin in (run["sha256"], d["restart"]["model"], *(r["model"] for r in rows)):
        require(len(pin) == 64 and len(bytes.fromhex(pin)) == 32, "Bad identity")
    last = None
    for i, row in enumerate(rows):
        metrics = row["interval"]
        # The empty initial slice is timed, but contributes no updates.
        require(set(row["scores"]) == {"practice", "validation"} and row["probe_s"] > 0
                and row["train_s"]+row["probe_s"] <= row["elapsed"] <= run["elapsed"]
                and (row["train_s"] >= 0 and metrics is None if i == 0 else
                     row["train_s"] > last["train_s"] and row["elapsed"] > last["elapsed"]
                     and len(metrics) == len(expected_metrics) and all(isfinite(x) and x >= 0 for x in metrics)
                     and all(abs(a-b) < 1e-6 for a, b in zip(metrics[3:5], overlaps[i-1], strict=True))),
                "Interval mismatch")
        for split, n in (("practice", 1536), ("validation", 1152)):
            check_panel(row["scores"][split], n, last and last["scores"][split])
        last = row
    final = last["scores"]["validation"]["cells"]["familiar"]
    counts = run["retention"]
    require(sum(counts) == final["change"]["retained"] and len(counts) == 48
            and all(type(n) is int and 0 <= n <= 24 for n in counts), "Wrong retention")


def cells(block):
    return [a+"_"+s for s in SIGNALS[:BLOCKS[block]] for a in ARCHES]


def audit(runs, block):
    reference, overlaps = design()
    by_cell = {}
    for cell, run in zip(cells(block), runs, strict=True):
        check(run, cell, reference, overlaps)
        by_cell[cell] = run["retention"]
    require(len({(r["design"]["initial"], r["design"]["torch"]) for r in runs}) == 1,
            "Not matched")
    result = {}
    for arch in ARCHES:
        for signal in SIGNALS[1:BLOCKS[block]:2]:
            for control in ("baseline", signal+"_shift"):
                result[f"{arch}_{signal}_minus_{control}"] = contrast(
                    by_cell[f"{arch}_{signal}"], by_cell[f"{arch}_{control}"])
        if block == "later":
            result[f"{arch}_early_minus_later"] = contrast(by_cell[arch+"_early"], by_cell[arch+"_later"])
    for signal in SIGNALS[:BLOCKS[block]]:
        result["packet_minus_sequence_"+signal] = contrast(
            by_cell["packet_"+signal], by_cell["sequence_"+signal])
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--block", choices=BLOCKS, required=True)
    p.add_argument("--source", type=Path)
    args = p.parse_args()
    if args.source:
        runs = [summarize(args.source, c) for c in cells(args.block)]
        audit(runs, args.block)
        with args.path.open("x") as f:
            for run in runs:
                print(json.dumps(run, allow_nan=False, separators=(",", ":")), file=f)
    runs = list(map(json.loads, args.path.read_bytes().splitlines()))
    effects = audit(runs, args.block)
    print(file_sha256(args.path))
    for r in runs:
        print(r["design"]["cell"], sum(r["retention"]), round(r["elapsed"], 2))
    print(effects)


if __name__ == "__main__":
    main()
