"""Audit consecutive composition boundaries without mistaking recovery for first acquisition."""

import argparse

from sss.suites.ascii_school.reader_substeps_persistence import FOLLOWUP, HORIZONS
from .reader_substeps import SIZES, require
from .reader_substeps_field_switch import symbols
from .reader_substeps_stalls import triggers
from .reader_substeps_trajectories import SEEDS, extended_cohort, retained, table


def acquisition(points):
    """Apply the original two-reading rule to both overlapping intervals."""
    require(len(points) == 3, "Need three boundaries")
    first, second = (triggers(points[i:i+2])[1] for i in (0, 1))
    if first:
        return "sustained" if second else "earlier only"
    return "later" if second else "unresolved"


def value_loss(prefix, counts):
    """Condition loss on actually passing the original final V comparison."""
    require(len(counts) == 2 and all(type(n) is int and 0 <= n <= SIZES["fresh"] for n in counts),
            "Wrong V counts")
    eligible = all(10*prefix[s]["fields"]["26"]["change"]["retained"] >= 9*SIZES[s]
                   for s in ("validation", "fresh"))
    return all(2*n < SIZES["fresh"] for n in counts) if eligible else "—"


def report(end):
    runs, steps = extended_cohort(end)
    intervals, answers, summary = [], [], []
    for seed in SEEDS:
        blocks = runs[seed]
        prefix = blocks[0]["rows"][-1]
        require(prefix["step"] == 12288, "Wrong V boundary")
        points, counts = [], []
        for step, block in zip(steps[2:], blocks[2:], strict=True):
            row = block["rows"][-1]
            require(step == row["step"] == 36864+len(points)*12288, "Nonadjacent readings")
            scores = row["scores"]
            points.append(tuple(scores[p]["native"]["cells"]["familiar"]["stages"][-1]["exact"]
                                for p in ("practice", "fresh")))
            counts.append(scores["fresh"]["fields"]["26"]["membership"]["strict"])
            if len(points) < 2:
                continue
            intervals.append((seed, step, *points[-2], *points[-1], *triggers(points[-2:]),
                              *counts[-2:], value_loss(prefix["scores"], counts[-2:]),
                              retained(scores, "familiar"), retained(scores, "omitted")))
            for family in ("familiar", "omitted"):
                cell = scores["fresh"]["native"]["cells"][family]
                n = cell["membership"]["n"]
                q = cell["stages"][-1]
                answers.append((seed, step, family, n, symbols(q, n), q["stop"], q["exact"],
                                q["stop"]-q["exact"], n-q["stop"]))
        if end == FOLLOWUP[-1]:
            summary.append((seed, acquisition(points[-3:])))
    result = dict(
        intervals=table("Seed|End|Prior practice|Prior fresh|Practice|Fresh|Stall|Acquired|Prior V|V|"
                        "V loss|Familiar gate|BA gate", intervals),
        answers=table("Seed|End|Family|N|Symbol|Stop|Both|Stop only|Missing stop", answers))
    if summary:
        result["persistence"] = table("Seed|Familiar acquisition across 73728, 86016, 98304", summary)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("end", type=int, choices=HORIZONS)
    print("\n\n".join(report(parser.parse_args().end).values()))
