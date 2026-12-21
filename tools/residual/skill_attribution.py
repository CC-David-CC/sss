"""Reconcile skill contributions with scheduled SSS decision windows."""

import csv
import sys
from math import isclose
from pathlib import Path
from statistics import mean

from .dense_history import check_horizon
from .dense_windows import summary
from .stage_pairs import SEEDS, read, require, write


def explain(rows, decision):
    n = decision["round"]
    check_horizon(n, False)
    width = n // 4
    cells = list(summary(rows, n, width=width))
    for split, metric, size in [
        ("fresh", "fresh", 168),
        ("frozen", "exact", 675),
        ("familiar", None, 168),
    ]:
        gains = []
        for seed in SEEDS:
            sample = [r for r in cells if r["seed"] == seed]
            require(
                sum(r[split + "_denominator"] for r in sample) == size * width,
                "Coverage mismatch",
            )
            for r in sample:
                r[split + "_contribution_pp"] = (
                    100 * (r[split + "_current"] - r[split + "_prior"]) / (size * width)
                )
            gains.append(sum(r[split + "_contribution_pp"] for r in sample))
        if metric:
            ref = decision[metric]
            require(
                all(
                    isclose(a, b, abs_tol=1e-10)
                    for a, b in zip(gains, ref["by_seed"], strict=True)
                )
                and isclose(mean(gains), ref["gain_pp"], abs_tol=1e-10),
                "Decision mismatch",
            )
    return cells


if __name__ == "__main__":
    root, dest = map(Path, sys.argv[1:])
    decision = read(root / "decisions.json")[-1]
    require(
        root.name == "dense" + str(decision["round"]) and not dest.exists(),
        "Expected scheduled report and new destination",
    )
    with (root / "skills.csv").open() as f:
        cells = explain(csv.DictReader(f), decision)
    write(dest, cells)
    for skill in sorted({r["skill"] for r in cells}):
        group = [r for r in cells if r["skill"] == skill]
        print(
            skill,
            *[
                round(mean(r[s + "_contribution_pp"] for r in group), 4)
                for s in ("fresh", "frozen", "familiar")
            ],
        )
