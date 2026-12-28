"""Distinguish location, correct use and offsetting counts in full two-lookup readings."""

import argparse
from hashlib import sha256
from itertools import product
from pathlib import Path

from sss.suites.ascii_school.reader_substeps import SEEDS
from .reader_ba_diagnostic import locations
from .reader_substeps import require
from .reader_substeps_lag import FIRST, MILESTONES, STEP
from .reader_substeps_lag_groups import ROOT, histories
from .reader_substeps_lag_loss import csv_bytes, indexed, scores


PLAN = "76054ddd2c2c23ed23294c53882f174e5b225ec71f9ec636a9f302964e181bf7"
BEFORE = 110592
AFTER = 122880
FLOORS = {"fresh": (250, 34), "validation": (253, 18)}
TABLES = {"practice": 64, "validation": 48, "fresh": 48}
ORDERS = {"familiar": 36, "omitted": 12}


def partition(n, original, first, second, both, joint):
    """Two-by-two table of both rows located versus a correct stopped answer."""
    require(all(type(z) is int for z in (n, original, first, second, both, joint))
            and n > 0 and max(0, first+second-n) <= both <= min(first, second) <= n
            and max(0, original+both-n) <= joint <= min(original, both) <= n,
            "Invalid overlap")
    both_wrong = both-joint
    other_right = original-joint
    other_wrong = n-both-other_right
    return dict(total=n, original=original, first=first, second=second, both=both, joint=joint,
                both_wrong=both_wrong, other_right=other_right, other_wrong=other_wrong,
                pct_both_given_right=100*joint/original if original else None,
                pct_right_given_both=100*joint/both if both else None)


def decompose(previous, current):
    """Changes in two disjoint counts, without assuming identity of individual successes."""
    require(previous["total"] == current["total"], "Different denominators")
    parts = {k+"_delta": current[k]-previous[k] for k in ("original", "joint", "other_right")}
    require(parts["original_delta"] == parts["joint_delta"]+parts["other_right_delta"], "Changed partition")
    a, b = parts["joint_delta"], parts["other_right_delta"]
    parts["offset"] = min(abs(a), abs(b)) if a*b < 0 else 0
    return parts


def probe(cell, n):
    public = scores(cell, n)
    require(cell["stages"][-1]["common"]["families"] == n, "Different number of groups")
    loc = locations(cell, "native")
    stats = partition(n, public["original"], loc["first"], public["second"], loc["both"], public["joint"])
    require(stats["other_right"] == loc["exact_first_only"]+loc["exact_first_miss"], "Unclassified successes")
    stats.update(strict=public["strict"])
    return stats


def majority(rows):
    """A joint majority implies a both-location majority at that same reading."""
    require(rows and all(b["step"]-a["step"] == STEP and a["total"] == b["total"]
                         for a, b in zip(rows[:-1], rows[1:], strict=True)), "Not consecutive")
    crossings = {}
    for name in ("both", "joint"):
        crossings[name] = next((x["step"] for x in rows if 2*x[name] > x["total"]), None)
    first, joint = crossings["both"], crossings["joint"]
    require(joint is None or first is not None and first <= joint, "Joint success outside its parent set")
    if not first:
        label = "neither_observed"
    elif not joint:
        label = "locations_only"
    elif first == joint:
        label = "same_reading"
    else:
        label = "locations_earlier"
    return dict(first_both=first, first_joint=joint, result=label,
                lag_updates=None if joint is None else joint-first)


def forecast(rows):
    subset = [a for a in rows if a["seed"] == 7613 and a["panel"] in FLOORS
              and a["orders"] == "familiar" and a["step"] in (BEFORE, AFTER)]
    target = {(a["panel"], a["step"]): a for a in subset}
    require(len(target) == len(subset) == 4, "Missing or repeated forecast panel")
    results = []
    for panel, baseline in FLOORS.items():
        before, after = (target[panel, t] for t in (BEFORE, AFTER))
        require((before["second"], before["joint"]) == baseline and
                before["total"] == after["total"] == 1728, "Reference changed")
        verdict = {}
        for k in ("second", "joint"):
            change = after[k]-before[k]
            verdict[k+"_start"] = before[k]
            verdict[k+"_end"] = after[k]
            verdict[k+"_direction"] = "rise" if change > 0 else "tie" if change == 0 else "fall"
        verdict["both_rose"] = verdict["second_direction"] == verdict["joint_direction"] == "rise"
        results.append(dict(seed=7613, panel=panel, start=BEFORE, end=AFTER, **verdict))
    return results


def assemble(runs, end):
    require(set(runs) == set(SEEDS) and end in MILESTONES, "Need three complete original histories")
    cells, crossings = [], []
    for seed in SEEDS:
        _, index = indexed(seed, runs[seed], end)
        for panel, orders in product(TABLES, ORDERS):
            rows = []
            for step in range(FIRST, end+1, STEP):
                item = index[step]["rows"][-1]["scores"][panel]["native"]["cells"][orders]
                group = probe(item, TABLES[panel]*ORDERS[orders])
                change = (decompose(rows[-1], group) if rows else
                          dict.fromkeys(("original_delta", "joint_delta", "other_right_delta", "offset")))
                rows.append(dict(seed=seed, panel=panel, orders=orders, step=step, **group, **change))
            cells.extend(rows)
            crossings.append(dict(seed=seed, panel=panel, orders=orders, **majority(rows)))
    return dict(readings=cells, crossings=crossings, forecast=forecast(cells))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("end", type=int, choices=MILESTONES)
    p.add_argument("--out", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    require(sha256((ROOT/"LAG-LINK-FORECAST.md").read_bytes()).hexdigest() == PLAN, "Different forecast")
    outputs = assemble(histories(args.end), args.end)
    dest = args.out or ROOT/f"lag-link-{args.end}"
    if args.write:
        dest.mkdir(exist_ok=True)
        require(all(not (dest/f"{k}.csv").exists() for k in outputs), "Output already exists")
    for key, rows in outputs.items():
        blob = csv_bytes(rows)
        path = dest/(key+".csv")
        if args.write:
            with path.open("xb") as f:
                f.write(blob)
        require(path.read_bytes() == blob, "Changed "+key)
        print(key, len(rows), sha256(blob).hexdigest())


if __name__ == "__main__":
    main()
