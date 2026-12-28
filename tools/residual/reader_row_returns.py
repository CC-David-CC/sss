"""How many of the same reorder pairs passed, failed and then passed again?"""

import argparse
import sys

from .reader_row_first import intersection
from .reader_row_loss import PARTS, SIZES, errors
from .reader_substeps_lag_loss import csv_bytes
from .reader_substeps_row_report import ARMS, ENDS, RECOVERY, SEEDS, analyze, blocks, require


def bounds(n, missed, passed):
    """Only use sizes. The failed set and every required success refer to the same starts."""
    return intersection(n, (missed, missed), *((k, k) for k in passed))


def classify(cells):
    """Split failures at 196608. Never add lower or upper bounds across subtypes."""
    pre, middle, *later = cells
    n = middle["total"]
    require(later and all(c["total"] == n and sum(c[k] for k in PARTS) == n
                          and all(type(c[k]) is int and c[k] >= 0 for k in PARTS)
                          and 0 <= c["joint"] <= c["exact"] <= n and c["passed"] + c["wrong_reorder_only"] == c["exact"]
                          for c in cells), "Changed population or partition")
    outside = (pre, *later)
    passed = [r["passed"] for r in outside]
    # A pair pass and correct native ranks with correct original answer
    # are both subsets of the correct originals at that reading.
    ranked = [(max(0, r["passed"]+r["joint"]-r["exact"]), min(r["passed"], r["joint"]))
              for r in outside]
    misses = dict(all=n-middle["passed"], original=n-middle["exact"])
    misses.update({k: middle[k] for k in PARTS[:-1]})
    for label, size in misses.items():
        lo, hi = bounds(n, size, passed)
        a, b = intersection(n, (size, size), *ranked)
        require(a <= lo and b <= hi, "Stronger test exceeds pair range")
        yield dict(miss=label, n=n, before=pre["passed"], missing=size, after=later[-1]["passed"],
                   lower=lo, upper=hi, ranked_lower=a, ranked_upper=b)


def results(grid, end):
    analyze(grid, end)
    steps = [step for step in RECOVERY.ends if step <= end]
    for seed in SEEDS:
        for arm in ARMS:
            for panel, sizes in SIZES.items():
                for family, n in zip(("familiar", "omitted"), sizes, strict=True):
                    cells = []
                    for step in (*ENDS[-2:], *steps):
                        scores = grid[seed, arm, step]["rows"][-1]["scores"]
                        cells.append(errors(scores[panel]["native"]["cells"][family], n))
                        if step in steps:
                            for r in classify(cells):
                                yield dict(seed=seed, arm=arm, panel=panel, orders=family, through=step, **r)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("end", type=int, choices=RECOVERY.ends[1::2])
    end = cli.parse_args().end
    sys.stdout.buffer.write(csv_bytes(list(results(blocks(end), end))))
