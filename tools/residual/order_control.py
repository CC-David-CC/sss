"""Expected gain counts after randomizing time within each question and window."""

import csv
import sys
from math import comb, fsum
from pathlib import Path

from .dense_turnover import report, survival


def expected(size, hits, starts, lag):
    if not (0 <= hits <= size and 0 <= lag and 1 <= starts <= size - lag - 1):
        raise ValueError("Invalid time window")
    return (
        starts * (size - hits) * comb(hits, lag + 1) / (size * comb(size - 1, lag + 1))
    )


def contrast(panel, history):
    observed = survival(panel, history)
    counts = [sum(k in h for h in history) for k in sorted(panel)]
    out = {"hits": sum(counts), "cases": 65 * len(counts)}
    for lag in (0, 1, 8, 32):
        out[f"actual_{lag}"] = observed[f"gain_through_{lag}" if lag else "gain"]
        out[f"expected_{lag}"] = fsum(expected(65, k, 32, lag) for k in counts)
    return out


if __name__ == "__main__":
    bank, root, docs = map(Path, sys.argv[1:])
    rows = []
    for end in range(512, 1793, 64):
        rows.extend(report(bank, root, docs / f"dense{end}", end, metric=contrast))
    w = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
