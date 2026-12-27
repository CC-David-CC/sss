"""Bound edit robustness without changing the program or assuming independent edits."""

import argparse

from sss.suites.ascii_school.reader_substeps_persistence import HORIZONS
from .reader_ba_diagnostic import locations
from .reader_ba_views import census, separate
from sss.suites.ascii_school.reader_substeps import panels
from .reader_substeps import require
from .reader_substeps_trajectories import SEEDS, extended_cohort, table


def joint(n, exact, key, order, strict):
    """Key and order pairs are both subsets of stopped original successes."""
    require(all(type(v) is int for v in (n, exact, key, order, strict))
            and 0 <= strict <= min(key, order) <= max(key, order) <= exact <= n, "Invalid edit totals")
    return max(strict, key+order-exact), min(key, order)


def retained(n, a, b, strict_a, strict_b, kept):
    """Six-view retention is known. Its union must also fit inside the larger union."""
    require(all(type(v) is int for v in (n, *a, *b, strict_a, strict_b, kept))
            and 0 <= kept <= strict_a <= a[0] <= a[1] <= n
            and kept <= strict_b <= b[0] <= b[1] <= n
            and strict_a+strict_b-kept <= n, "Invalid retention totals")
    return max(kept, a[0]+b[0]-n), min(a[1], b[1], a[1]+b[1]-strict_a-strict_b+kept)


def bounds(cell):
    q = cell["stages"][-1]
    key, order = (q["edits"][name]["both"] for name in ("key", "order"))
    n = cell["membership"]["n"]
    lo, hi = joint(n, q["exact"], key, order, q["strict"])
    # Both top locations correct on the original. Their correctness on edits is unknown.
    right = locations(cell, "native")["exact_both"]
    return (lo, hi), (max(0, lo+right-q["exact"]), min(hi, right))


def span(pair):
    return str(pair[0]) if pair[0] == pair[1] else f"{pair[0]}–{pair[1]}"


def reordered(familiar, omitted, size):
    """Five views each permute the original calls across the four programs."""
    a, b = separate(familiar, omitted, size)
    original = a[0]+b[0]
    kept = a[3]+b[3]
    after = familiar["common"]["exact"]+omitted["common"]["exact"]-5*original
    return original, after, kept, original-kept, after-kept


def report(end):
    runs, steps = extended_cohort(end)
    tables = {}
    reorder = []
    for panel, pairs in panels().items():
        size = census(pairs)
        rows = []
        for seed in SEEDS:
            for family in ("familiar", "omitted"):
                prior = None
                for step, block in zip(steps, runs[seed], strict=True):
                    if step < 49152:
                        continue
                    row = block["rows"][-1]
                    require(row["step"] == step, "Wrong checkpoint")
                    cell = row["scores"][panel]["native"]["cells"][family]
                    q = cell["stages"][-1]
                    if family == "familiar":
                        omitted = row["scores"][panel]["native"]["cells"]["omitted"]["stages"][-1]
                        reorder.append((panel, seed, step, 4*size, *reordered(q, omitted, size)))
                    n = cell["membership"]["n"]
                    both, located = bounds(cell)
                    overlap = "—"
                    if prior:
                        before, six = prior
                        overlap = span(retained(n, before, both, six, q["strict"], cell["change"]["retained"]))
                    rows.append((seed, family, step, q["exact"], q["edits"]["key"]["both"],
                                 q["edits"]["order"]["both"], span(both), span(located), overlap,
                                 q["strict"]))
                    prior = both, q["strict"]
        tables[panel] = table("Seed|Family|Step|Original|Key pair|Order pair|All three|"
                              "Also located|Kept three|Six views", rows)
    tables["reorder"] = table("Panel|Seed|Step|N|Original|Reordered|Both|Lost|Gained", reorder)
    return tables


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("end", type=int, choices=HORIZONS)
    for section in report(parser.parse_args().end).values():
        print(section, end="\n\n")
