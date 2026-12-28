"""Check the practice loss direction available before each later reading."""

import argparse
from collections import Counter
from csv import DictWriter
from hashlib import sha256
from io import StringIO
from itertools import product
from math import fsum, isfinite
from pathlib import Path

from sss.suites.ascii_school.reader_substeps import SEEDS
from .reader_ba_diagnostic import locations
from .reader_substeps import require
from .reader_substeps_direct_fit import windows_of
from .reader_substeps_lag import FIRST, MILESTONES, STEP, classify
from .reader_substeps_lag_groups import BASE, ROOT, histories


PLAN = "97e1d187ee64901765bdc0f31a8754c68c0f6a55f8290f999d11c606171d5d3a"
MEASURES = ("answer", "objective")
SIGNS = ("rise", "fall", "tie")
PANELS = ("fresh", "validation")
SKILLS = dict(familiar=1728, omitted=576)
SCORES = ("original", "strict", "second", "joint")


def direction(x):
    require(isfinite(x), "Nonfinite contrast")
    return "rise" if x > 0 else "fall" if x < 0 else "tie"


def losses(block):
    """Use all 12,288 updates, including partial epochs touching a reading."""
    v, = windows_of(block, STEP)
    a, h, u, w = (v[i] for i in (0, 1, 8, 9))
    require(min(a, h, u, w) >= 0, "Negative loss component")
    return dict(answer=a, objective=fsum((a, h*.25, u*.125, w*.125)))


def earlier(points, anchor):
    """Never use a measurement after the forecast boundary."""
    steps = range(FIRST, anchor+1, STEP)
    require(anchor in range(BASE, MILESTONES[-1], STEP) and all(t in points for t in steps),
            "Not a complete prefix")
    fit, both = [], []
    for step in steps:
        p, f = points[step]
        require(type(p) is type(f) is int and 0 <= p <= 2304 and 0 <= f <= 1728,
                "Invalid familiar counts")
        if p >= 2189:
            fit.append(step)
            if f >= 1556:
                both.append(step)
    pairs = [s for s in both if s-STEP in both]
    interrupted = [s for s in steps if fit and s > fit[0] and s not in fit]
    return dict(practice=points[anchor][0], fresh=points[anchor][1],
                first_fit=fit[0] if fit else None, first_joint=both[0] if both else None,
                first_pair_start=pairs[0]-STEP if pairs else None,
                first_pair_confirmed=pairs[0] if pairs else None,
                current_pair=int(anchor in pairs), ever_pair=int(bool(pairs)),
                fit_breaks=" ".join(map(str, interrupted)))


def signals(index, points, seed, anchor):
    """Differences of consecutive block means, with the later block ending at the anchor."""
    before, now = [losses(index[t]) for t in (anchor-STEP, anchor)]
    row = dict(seed=seed, anchor=anchor, next_step=anchor+STEP, **earlier(points, anchor))
    for key in MEASURES:
        diff = now[key]-before[key]
        row.update({key+"_prior": before[key], key: now[key],
                    key+"_difference": diff, key+"_direction": direction(diff)})
    return row


def scores(item, total):
    end = item["stages"][-1]
    route = locations(item, "native")
    out = dict(original=end["exact"], strict=end["strict"], second=route["second"],
               joint=route["exact_both"])
    require(all(type(x) is int and 0 <= x <= total for x in out.values())
            and item["membership"] == dict(n=total, strict=out["strict"])
            and out["strict"] <= out["original"] <= end["stop"] <= total
            and out["joint"] <= min(out["second"], out["original"]), "Inconsistent original or linked count")
    return out


def results(a, b, n):
    before, now = scores(a, n), scores(b, n)
    r, g, l = (b["change"][k] for k in ("retained", "gained", "lost"))
    require(all(type(x) is int and x >= 0 for x in (r, g, l))
            and r+l == before["strict"] and r+g == now["strict"] and r+l+g <= n,
            "Inconsistent strict transition")
    out = dict(n=n, strict_retained=r, strict_gained=g, strict_lost=l)
    for key in SCORES:
        diff = now[key]-before[key]
        out.update({key+"_start": before[key], key+"_end": now[key], key+"_change": diff,
                    key+"_headroom": n-before[key], key+"_per_1000": 1000*diff/STEP})
    return out


def indexed(seed, blocks, end):
    steps = range(FIRST, end+1, STEP)
    require(seed in SEEDS and end in MILESTONES and len(steps) == len(blocks), "Wrong interval count")
    points, index = {}, {}
    for block, t in zip(blocks, steps, strict=True):
        d, last = block["design"], block["rows"][-1]
        require(d["arch"] == "packet" and d["seed"] == seed and d["schedule"] == "staged"
                and d["start"] == t-STEP and last["step"] == t
                and not d["mini"] and d.get("phase", 0) == 0 and d.get("stream", seed) == seed,
                "Wrong history or block order")
        points[t] = tuple(last["scores"][k]["native"]["cells"]["familiar"]["stages"][-1]["exact"]
                          for k in ("practice", "fresh"))
        index[t] = block
    return points, index


def panels(block):
    return {k: block["rows"][-1]["scores"][k]["native"]["cells"] for k in PANELS}


def frequency(cells):
    """Descriptive tally. A repeated seed is not a new training replicate."""
    out = []
    for metric, split, task, score in product(MEASURES, PANELS, SKILLS, SCORES):
        view = [x for x in cells if (x["panel"], x["orders"]) == (split, task)]
        for label in SIGNS:
            group = [x for x in view if x[metric+"_direction"] == label]
            counts = Counter(direction(x[score+"_change"]) for x in group)
            out.append(dict(metric=metric, direction=label, panel=split, orders=task, score=score,
                            intervals=len(group), seeds=len({x["seed"] for x in group}),
                            rises=counts["rise"], falls=counts["fall"], ties=counts["tie"],
                            already_perfect=sum(x[score+"_headroom"] == 0 for x in group)))
    return out


def analyze(runs, end):
    require(set(runs) == set(SEEDS) and end in MILESTONES, "Need every registered seed at one milestone")
    predictors, changes, diagnoses = [], [], []
    for seed in SEEDS:
        points, index = indexed(seed, runs[seed], end)
        official = classify(points, end)
        diagnoses.append(dict(seed=seed, end=end, **official))
        for anchor in range(BASE, end, STEP):
            pred = signals(index, points, seed, anchor)
            predictors.append(pred)
            previous, following = [panels(index[t]) for t in (anchor, anchor+STEP)]
            for panel, (skill, n) in product(PANELS, SKILLS.items()):
                values = results(previous[panel][skill], following[panel][skill], n)
                changes.append(dict(seed=seed, anchor=anchor, next_step=anchor+STEP, panel=panel,
                                    orders=skill, answer_direction=pred["answer_direction"],
                                    objective_direction=pred["objective_direction"], **values))
    return dict(signals=predictors, changes=changes, frequencies=frequency(changes), acquisition=diagnoses)


def csv_bytes(rows):
    dest = StringIO()
    writer = DictWriter(dest, fieldnames=tuple(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return dest.getvalue().encode()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("end", type=int, choices=MILESTONES)
    p.add_argument("--out", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    require(sha256((ROOT/"LAG-LOSS-PLAN.md").read_bytes()).hexdigest() == PLAN, "Different loss plan")
    folder = args.out or ROOT/f"lag-loss-{args.end}"
    outputs = analyze(histories(args.end), args.end)
    if args.write:
        folder.mkdir(exist_ok=True)
        require(all(not (folder/(key+".csv")).exists() for key in outputs), "Existing loss report")
    for key, rows in outputs.items():
        payload = csv_bytes(rows)
        path = folder/(key+".csv")
        if args.write:
            with path.open("xb") as f:
                f.write(payload)
        require(payload == path.read_bytes(), "Different "+key)
        print(key, len(rows), sha256(payload).hexdigest())


if __name__ == "__main__":
    main()
