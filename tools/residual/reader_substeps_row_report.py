"""Compare original, fixed and changing practice layouts at the locked readings."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

from sss.suites.ascii_school.reader_substeps_row_order import ARMS, ENDS, FORK, PLAN, SEEDS, STEP
from sss.suites.ascii_school.reader_substeps_row_recovery import BLOCKS, RECOVERY
from .reader_substeps import SIZES, require
from .reader_substeps_lag_groups import ROOT
from .reader_substeps_lag_loss import csv_bytes
from .reader_substeps_longer import cohort
from .reader_substeps_order_outcomes import diagnoses, location_counts
from .reader_substeps_order_pairs import WIDTHS
from .reader_substeps_row_check import schedule, verify
from .reader_substeps_trajectories import retained


MILESTONES = ENDS[1::2]
REPORTS = MILESTONES+RECOVERY.ends[1::2]
METRICS = ("order_both", "exact", "key_both", "order_flips", "key_flips",
           "first", "second", "both", "joint", "strict", "retained")


def blocks(end):
    """Validate the original histories once and bind each new branch to them."""
    require(end in REPORTS and type(end) is int, "Unknown milestone")
    extended = end in RECOVERY.ends
    if extended:
        doc = ROOT.parents[1]/"SUBSTEPS-ROW-RECOVERY.md"
        require(sha256(doc.read_bytes()).hexdigest() == RECOVERY.protocol, "Different recovery design")
    require(sha256((ROOT.parents[1]/"SUBSTEPS-ROW-ORDER.md").read_bytes()).hexdigest() == PLAN,
            "Different practice design")
    grid = {}
    for seed, chain in cohort(RECOVERY.ends[-1] if extended else ENDS[-1]).items():
        for block in chain:
            step = block["rows"][-1]["step"]
            if FORK <= step <= end:
                require("presentation" not in block["design"], "Expected original history")
                grid[seed, "original", step] = block
    jobs = list(schedule())
    if extended:
        jobs.extend(schedule(recovery=True))
    for seed, arm, step in jobs:
        if step > end:
            continue
        prior = grid[seed, arm if step > ENDS[0] else "original", step-STEP]
        block = json.loads((ROOT/f"rows-{seed}-{arm}-{step}.json").read_bytes())
        require(block["design"]["seed"] == seed and block["rows"][-1]["step"] == step,
                "Changed branch identity")
        grid[seed, arm, step] = verify(block, prior, arm)
    if extended:
        prior = [grid[7614, "varying", t]["rows"][-1]["scores"]["fresh"]["native"] for t in ENDS[-2:]]
        require([p["cells"]["familiar"]["stages"][-1]["edits"]["order"]["both"] for p in prior]
                == [1722, 1264], "Different preregistered comparison")
    return grid


def matched(designs, step):
    """The changed arms share a first update and split proof only at the fork."""
    original, fixed, varying = designs
    for key in ("seed", "start", "order", "tokens", "composition"):
        require(original[key] == fixed[key] == varying[key], "Unmatched "+key)
    a, b = fixed["presentation"], varying["presentation"]
    require(a["batches"] == b["batches"] and a["layouts"] != b["layouts"], "Unmatched layouts")
    if step == ENDS[0]:
        require(a["first"] == b["first"], "Different partial pass")
        for key in ("parent", "initial", "boundary"):
            require(original[key] == fixed[key] == varying[key], "Unmatched fork "+key)
        require(fixed["restart"] == varying["restart"], "Different first updates")


def contrast(values):
    """Count paired endpoint differences without inferring missing group intersections."""
    require(set(values) == set(ARMS), "Missing control")
    result = {}
    for left, right in (("fixed", "original"), ("varying", "original"), ("varying", "fixed")):
        prefix = left+"_minus_"+right+"_"
        for k in METRICS:
            result[prefix+k] = values[left][k]-values[right][k]
        result[prefix+"tradeoff"] = (result[prefix+"order_both"] > 0 and
                                      min(result[prefix+"exact"], result[prefix+"key_both"]) < 0)
    return result


def consistency(deltas):
    """A zero is a tie. Keep the two final observations and each seed separate."""
    require(len(deltas) == 2 and all(type(n) is int for n in deltas), "Need two readings")
    return dict(earlier=deltas[0], later=deltas[1], ties=deltas.count(0), positive=min(deltas) > 0)


def analyze(grid, end):
    require(end in REPORTS and type(end) is int, "Unknown milestone")
    steps = RECOVERY.ends if end in RECOVERY.ends else ENDS
    readings, pairs, controls, gates, final = [], [], [], [], []
    expected = {(s, a, t) for s in SEEDS for a in ARMS for t in BLOCKS if t <= end}
    require(set(grid) == expected | {(s, "original", FORK) for s in SEEDS}
            and len({v["sha256"] for v in grid.values()}) == len(grid), "Incomplete or repeated blocks")
    for seed in SEEDS:
        for step in steps:
            if step > end:
                break
            matched([grid[seed, a, step]["design"] for a in ARMS], step)
            rows = {a: grid[seed, a, step]["rows"][-1]["scores"] for a in ARMS}
            for arm, scores in rows.items():
                gates.append(dict(seed=seed, step=step, arm=arm,
                                  **{f: retained(scores, f) for f in WIDTHS}))
            for split, size in SIZES.items():
                for family, width in WIDTHS.items():
                    key = dict(seed=seed, step=step, panel=split, orders=family)
                    values = {}
                    for arm, scores in rows.items():
                        cell = scores[split]["native"]["cells"][family]
                        prior = grid[seed, arm if step > ENDS[0] else "original", step-STEP]
                        old = prior["rows"][-1]["scores"][split]["native"]["cells"][family]
                        data = location_counts(cell, size//24*width)
                        require(data["retained"]+data["lost"] == old["membership"]["strict"]
                                and data["retained"]+data["gained"] == data["strict"]
                                and data["strict"]+data["lost"] <= data["total"], "Broken retention")
                        readings.append(dict(**key, arm=arm, **data))
                        controls.append(dict(**key, arm=arm, **diagnoses(scores[split], family)))
                        values[arm] = data
                    pairs.append(dict(**key, **contrast(values)))
        if end == steps[-1]:
            for split in ("fresh", "validation"):
                deltas = [r["varying_minus_fixed_order_both"] for r in pairs
                          if (r["seed"], r["panel"], r["orders"]) == (seed, split, "familiar")
                          and r["step"] in steps[-2:]]
                final.append(dict(seed=seed, panel=split, **consistency(deltas)))
    tables = dict(readings=readings, comparisons=pairs, controls=controls, gates=gates)
    if final:
        tables["consistency"] = final
    if end in RECOVERY.ends:
        from .reader_substeps_row_recovery import supplement
        tables.update(supplement(grid, readings, end))
    return tables


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("end", choices=REPORTS, type=int)
    p.add_argument("--out", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    tables = analyze(blocks(args.end), args.end)
    dest = args.out or ROOT/f"rows-{args.end}"
    if args.write:
        dest.mkdir()
    for name, rows in tables.items():
        data = csv_bytes(rows)
        path = dest/(name+".csv")
        if args.write:
            with path.open("xb") as stream:
                stream.write(data)
        require(path.read_bytes() == data, "Different "+name)
        print(name, len(rows), sha256(data).hexdigest())


if __name__ == "__main__":
    main()
