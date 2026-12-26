"""Public pair-level totals, retention and crossed sensitivity for the 30M readers."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
from random import Random

from sss.records import file_sha256
from sss.suites.ascii_school.reader_transfer import SEEDS, panel
from .reader_evidence import check, reduce_run

CELLS = ("sequence_copy", "packet_copy", "sequence_on", "packet_on", "sequence_off", "packet_off")
CONTRASTS = (("packet_on", "sequence_on"), ("packet_off", "sequence_off"),
             ("packet_on", "packet_off"), ("sequence_on", "sequence_off"))
PANELS = dict(pairs=192, atoms=48)


def counts(a, b, novel):
    groups = panel("confirmation", novel)
    blocks = defaultdict(int)
    for g, first, last in zip(groups, a, b, strict=True):
        key = tuple(sorted(row[-1] for row in g["original"].rows))
        blocks[key] += int(first and last)
    return [blocks[k] for k in sorted(blocks)]


def reduce(root, seed, cell):
    run = reduce_run(root, seed, cell)
    if not cell.endswith("copy"):
        raw = json.loads((root/str(seed)/cell/"run.json").read_bytes())
        a, b = [r["confirmation"] for r in raw["rows"][-2:]]
        run["retained_counts"] = {k: counts(a[k]["groups"], b[k]["groups"], k == "atoms")
                                  for k in PANELS}
    return run


def interval(left, right):
    n = len(left[0])
    if (len(left) != 3 or len(right) != 3 or any(len(v) != n for v in left+right)
            or any(type(x) is not int or not 0 <= x <= 16 for v in left+right for x in v)):
        raise ValueError("Incomplete crossed design")
    delta = [[x-y for x, y in zip(a, b, strict=True)] for a, b in zip(left, right, strict=True)]
    rng = Random(7411)
    draws = []
    for _ in range(2000):
        seeds = rng.choices(range(3), k=3)
        pairs = rng.choices(range(n), k=n)
        draws.append(sum(delta[s][i] for s in seeds for i in pairs))
    draws.sort()
    return dict(total=3*n*16, delta=sum(map(sum, delta)), low=draws[49], high=draws[1949])


def gate(main, positive, panel_name):
    n = PANELS[panel_name]
    readings = [r["confirmation"][panel_name] for r in main["rows"][-2:]]
    a, b = readings
    copy = positive["rows"][-1]["confirmation"][panel_name]["stages"][-1]["exact"]
    wrong = max(p["patches"][k]["strict"] for p in readings for k in ("mask", "exchange"))
    retained = b["transition"]["retained"]
    bins = main["retained_counts"][panel_name]
    if (len(bins)*16 != n or sum(bins) != retained
            or retained+b["transition"]["lost"] != a["stages"][-1]["strict"]
            or retained+b["transition"]["gained"] != b["stages"][-1]["strict"]):
        raise ValueError("Bad paired retention")
    return dict(copy=copy, worst_negative=wrong, retained=retained,
                passed=min(copy, retained)*100 >= 95*n and wrong*100 <= 5*n)


def verify(run, seed, cell):
    check(run, seed, cell)
    if run["peak"] <= 0 or run["save_s"] <= 0 or run["elapsed"] < run["rows"][-1]["elapsed"]:
        raise ValueError("Missing cost")
    last, ever = {}, {}
    for r in run["rows"]:
        for split in ("validation", "confirmation"):
            for name, p in r.get(split, {}).items():
                key = split, name
                if "groups" in p:
                    raise ValueError("Private mask")
                new = p["stages"][-1]["strict"]
                if key in last:
                    t = p["transition"]
                    if (min(t.values()) < 0 or t["retained"]+t["lost"] != last[key]
                            or t["retained"]+t["gained"] != new or t["recovered"] > t["gained"]
                            or t["recovered"] > ever[key]-last[key]):
                        raise ValueError("Inconsistent transitions")
                    ever[key] += t["gained"]-t["recovered"]
                else:
                    ever[key] = new
                if ever[key] > PANELS[name]:
                    raise ValueError("Too many groups")
                last[key] = new


def summary(rows):
    index = {}
    for run, (seed, cell) in zip(rows, ((s, c) for s in SEEDS for c in CELLS), strict=True):
        verify(run, seed, cell)
        index[seed, cell] = run
    for seed in SEEDS:
        if len({index[seed, c]["design"]["initial"] for c in CELLS}) != 1:
            raise ValueError("Unmatched seed")
    report = {}
    for name in PANELS:
        cells = {}
        for cell in CELLS[2:]:
            copy = cell.split("_")[0]+"_copy"
            readings = [gate(index[s, cell], index[s, copy], name) for s in SEEDS]
            cells[cell] = dict(seeds=readings, passed=all(r["passed"] for r in readings))
        effects = {}
        for a, b in CONTRASTS:
            effects[f"{a}-{b}"] = interval(*[[index[s, cell]["retained_counts"][name]
                                             for s in SEEDS] for cell in (a, b)])
        report[name] = dict(cells=cells, effects=effects)
    return report


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--source", type=Path)
    args = p.parse_args()
    curves, result = args.folder/"curves.jsonl", args.folder/"summary.json"
    if args.source:
        rows = [reduce(args.source, seed, cell) for seed in SEEDS for cell in CELLS]
        report = summary(rows)
        args.folder.mkdir()
        with curves.open("x") as f:
            for r in rows:
                print(json.dumps(r, separators=(",", ":"), allow_nan=False), file=f)
        with result.open("x") as f:
            print(json.dumps(report, indent=2, allow_nan=False), file=f)
    rows = list(map(json.loads, curves.read_bytes().splitlines()))
    report = summary(rows)
    if report != json.loads(result.read_bytes()):
        raise ValueError("Changed report")
    print(file_sha256(curves), file_sha256(result))
    for name, group in report.items():
        for cell, info in group["cells"].items():
            print(name, cell, [x["retained"] for x in info["seeds"]], info["passed"])


if __name__ == "__main__":
    main()
