"""Matched retention and elapsed-time comparisons for the equality study."""

import csv
import sys
from itertools import product
from pathlib import Path

from sss.suites.ascii_school.residual_report import require


def index(path):
    with path.open() as f:
        rows = list(csv.DictReader(f))
    cells = {(int(r["seed"]), r["arm"], int(r["updates"])): r for r in rows}
    require(
        set(cells) == set(product(range(4201, 4204), "PS", (0, 24, 48)))
        and len(rows) == 18,
        "Incomplete or duplicate trial",
    )
    return cells


def compare(root, blocked=False):
    x = index(root / ("replay.csv" if blocked else "trials.csv"))
    y = index(root / ("blocked.csv" if blocked else "replay.csv"))
    for arm in "PS":
        for seed in range(4201, 4204):
            base = x[seed, arm, 0]
            require(base == y[seed, arm, 0], "Changed GPU baseline")
            a, b = x[seed, arm, 48], y[seed, arm, 48]
            row = {"seed": seed, "arm": arm}
            for key in ("groups", "exact", "fresh", "other_fresh", "frozen", "lost"):
                row[key + "_change"] = int(b[key]) - int(a[key])
            names = ("replay", "blocked") if blocked else ("focused", "replay")
            for name, r in zip(names, (a, b), strict=True):
                t = float(r["elapsed"])
                require(0 < t < float("inf"), "Bad elapsed time")
                net = int(r["frozen"]) - int(base["frozen"])
                row[name + "_gained"] = net + int(r["lost"])
                row[name + "_net_per_second"] = net / t
            yield row


if __name__ == "__main__":
    require(sys.argv[2:] in ([], ["--blocked"]), "Unknown option")
    data = list(compare(Path(sys.argv[1]), bool(sys.argv[2:])))
    writer = csv.DictWriter(sys.stdout, list(data[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(data)
