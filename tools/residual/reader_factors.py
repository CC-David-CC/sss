"""Verify off-diagonal comparisons against all original address cells."""

import argparse
import json
from pathlib import Path
from random import Random

from sss.records import file_sha256
from sss.suites.ascii_school.reader_factors import CELLS, SEEDS, schedule
from .audit_structured_replication import require
from .reader_address import audit as diagonal, check, controls_pass, practice_design, summarize, tables


def components(grid):
    """Scale integer sums once. Keep all three factors on the same denominator."""
    require(len(grid) == 3 and all(len(row) == 3 for row in grid), "Wrong factor grid")
    rows = list(map(sum, grid))
    cols = list(map(sum, zip(*grid)))
    total = sum(rows)
    a = sum((3*v-total)**2 for v in rows)*3
    b = sum((3*v-total)**2 for v in cols)*3
    c = sum((9*grid[i][j]-3*rows[i]-3*cols[j]+total)**2 for i in range(3) for j in range(3))
    require(a+b+c == sum((9*v-total)**2 for row in grid for v in row), "Invalid decomposition")
    scale = 9*(9*1152)**2
    return dict(initial=a/scale, order=b/scale, interaction=c/scale, contrast=(a-b)/scale,
                initial_range=(max(rows)-min(rows))/3456, order_range=(max(cols)-min(cols))/3456)


def estimate(correct, shift, controls):
    pairs = {(i, j) for i in SEEDS for j in SEEDS}
    require(set(correct) == set(shift) == pairs and all(
        len(vals) == 48 and all(type(x) is int and 0 <= x <= 24 for x in vals)
        for data in (correct, shift) for vals in data.values()), "Incomplete retention")
    diff = {k: [x-y for x, y in zip(correct[k], shift[k])] for k in pairs}

    def grid(data, indices):
        return [[sum(data[i, j][t] for t in indices) for j in SEEDS] for i in SEEDS]

    observed = grid(diff, range(48))
    parts = components(observed)
    rng = Random(7660)
    draws = sorted(components(grid(diff, rng.choices(range(48), k=48)))["contrast"] for _ in range(2000))
    lo, hi = draws[49], draws[1949]
    lead = None
    if controls and lo > 0 and parts["initial"] > max(parts["order"], parts["interaction"]) and parts["initial_range"] >= .05:
        lead = "initial"
    if controls and hi < 0 and parts["order"] > max(parts["initial"], parts["interaction"]) and parts["order_range"] >= .05:
        lead = "order"
    return dict(correct=grid(correct, range(48)), shifted=grid(shift, range(48)), difference=observed,
                components=parts, interval=[lo, hi], lead=lead, controls=controls,
                reliable=controls and min(map(sum, correct.values()))*10 >= 9*1152
                and min(map(sum, diff.values()))*20 >= 1152)


def audit(reference, runs, rounds=8):
    diagonal(reference, 10)
    data = tables()
    plans = {s: practice_design(data, s) for s in SEEDS}
    grid = {(r["design"]["seed"], r["design"]["seed"], r["design"]["cell"]): r
            for r in reference if r["design"]["cell"] in CELLS}
    for (seed, order, cell), run in zip(schedule(rounds), runs, strict=True):
        check(run, seed, cell, plans[order])
        anchor = grid[seed, seed, cell]
        require(all(run["design"][k] == anchor["design"][k] for k in ("torch", "initial"))
                and run["rows"][0]["scores"] == anchor["rows"][0]["scores"], "Initial replay drift")
        grid[seed, order, cell] = run
    out = {}
    for arch in ("packet", "sequence"):
        a, b = arch+"_route", arch+"_route_shift"
        arms = [{(i, j): v["retention"] for (i, j, c), v in grid.items() if c == arm} for arm in (a, b)]
        if all(len(x) == 9 for x in arms):
            ok = all(controls_pass(r) for (_, _, c), r in grid.items() if c in (a, b))
            out[arch] = estimate(*arms, ok)
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--reference", type=Path, nargs="+", required=True)
    p.add_argument("--rounds", type=int, default=8)
    p.add_argument("--source", type=Path)
    a = p.parse_args()
    ref = [json.loads(row) for path in a.reference for row in path.read_bytes().splitlines()]
    if a.source:
        runs = [summarize(a.source/str(seed)/str(order), c) for seed, order, c in schedule(a.rounds)]
        audit(ref, runs, a.rounds)
        with a.path.open("x") as f:
            for r in runs:
                print(json.dumps(r, allow_nan=False, separators=(",", ":")), file=f)
    rows = list(map(json.loads, a.path.read_bytes().splitlines()))
    print(audit(ref, rows, a.rounds))
    for key, r in zip(schedule(a.rounds), rows, strict=True):
        print(key, sum(r["retention"]), controls_pass(r), round(r["elapsed"], 2))
    print(file_sha256(a.path))


if __name__ == "__main__":
    main()
