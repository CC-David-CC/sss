"""Separate within-program generalization from edits that change the requested program."""

import argparse

from .reader_ba_views import within
from .reader_substeps_curricula import ARCHES, CONTROLS, SEEDS, cohort, linked, require, table
from .reader_substeps_middle import permutation_audit
from .reader_substeps_program import bounds, retained, span
from .reader_substeps_switch_edits import errors


def difference(a, b):
    """Outer bounds on staged minus control. The overlaps can be dependent."""
    require(all(type(x) is int for x in (*a, *b)) and 0 <= a[0] <= a[1] and 0 <= b[0] <= b[1],
            "Invalid retention ranges")
    return a[0]-b[1], a[1]-b[0]


def diagnose(previous, current, n):
    exact, key, flips, order, changed, six = within(current["stages"][-1], n)
    wrong, same_wrong = errors(n, exact, key, flips, order, changed)
    now, located = bounds(current)
    kept = retained(n, bounds(previous)[0], now, previous["stages"][-1]["strict"],
                    six, current["change"]["retained"])
    return (exact, key, order, span(wrong), same_wrong, span(now), span(located), span(kept)), kept


def report(arch, control, staged, other):
    require(arch in ARCHES and control in CONTROLS and tuple(staged) == tuple(other) == SEEDS,
            "Incomplete schedule comparison")
    details, deltas = [], []
    for seed in SEEDS:
        rows = {}
        for schedule, runs in (("staged", staged), (control, other)):
            pair = runs[seed][-2:]
            rows[schedule] = []
            for step, block in zip((36864, 49152), pair, strict=True):
                design, row = block["design"], block["rows"][-1]
                require((design["seed"], design["arch"], design["schedule"], row["step"]) ==
                        (seed, arch, schedule, step), "Wrong reading")
                rows[schedule].append(row)
        for a, b in zip(staged[seed][-2:], other[seed][-2:], strict=True):
            linked(a, b)
        for panel, width in (("practice", 768), ("validation", 576), ("fresh", 576)):
            for name, n in (("familiar", 3*width), ("omitted", width)):
                ranges, six = [], []
                for schedule, readings in rows.items():
                    prior, current = (r["scores"][panel]["native"]["cells"][name] for r in readings)
                    require(prior["membership"]["n"] == current["membership"]["n"] == n, "Changed panel")
                    counts, kept = diagnose(prior, current, n)
                    ranges.append(kept)
                    six.append(current["change"]["retained"])
                    details.append((seed, panel, name, schedule, *counts, six[-1]))
                low, high = difference(*ranges)
                deltas.append((seed, panel, name, low, high, six[0]-six[1]))
    return dict(
        details=table("Seed|Panel|Family|Schedule|Exact|Key pair|Order pair|Both wrong flips|"
                      "Same wrong|Three|Also located|Kept three|Kept six", details),
        differences=table("Seed|Panel|Family|Lower bound|Upper bound|Six-view gain", deltas),
        reorder=permutation_audit((("staged", staged), (control, other))))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("arch", choices=ARCHES)
    parser.add_argument("control", choices=CONTROLS)
    args = parser.parse_args()
    result = report(args.arch, args.control, cohort(args.arch, "staged"), cohort(args.arch, args.control))
    print("\n\n".join(result.values()))
