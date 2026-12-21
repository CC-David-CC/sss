"""Compare block-mean trends in fresh and frozen scores at equal round horizons."""

import csv
import math
import sys
from pathlib import Path
from statistics import linear_regression, mean

from .dense_speed import slopes


def trends(rounds, timers, blocks=6):
    if type(blocks) is not int or blocks < 2:
        raise ValueError("Need at least two blocks")
    expected = {(r["seed"], r["end"]): r for r in slopes(rounds) if r["end"] > 512}
    frozen = {}
    for row in rounds:
        frozen.setdefault(int(row["seed"]), []).append(int(row["exact"]))
    series = {}
    for t in timers:
        seed, end = int(t["seed"]), int(t["end"])
        r = expected.pop((seed, end), None)
        dt = float(t["runner_seconds"])
        if (
            not r
            or not math.isfinite(dt)
            or dt < r["seconds"]
            or float(t["fresh"]) != r["fresh"]
            or int(t["width"]) != 64
        ):
            raise ValueError("Invalid timing record")
        series.setdefault(seed, {})[end] = (
            dt,
            r["fresh"],
            mean(frozen[seed][end - 64 : end]),
        )
    if expected or set(series) != {4201, 4202, 4203}:
        raise ValueError("Incomplete timing records")
    for seed, history in sorted(series.items()):
        ends = sorted(history)
        if len(ends) < blocks:
            raise ValueError("Insufficient history")
        for k in range(len(ends) - blocks, -1, -blocks):
            chunk = ends[k : k + blocks]
            times = []
            elapsed = 0
            for end in chunk:
                dt = history[end][0]
                times.append(elapsed + dt / 2)
                elapsed += dt
            row = {
                "seed": seed,
                "start": chunk[0] - 63,
                "end": chunk[-1],
                "runner_seconds": elapsed,
            }
            for col, name in enumerate(("fresh", "frozen"), 1):
                y = [history[end][col] for end in chunk]
                row[name + "_mean"] = mean(y)
                row[name + "_per_1000s"] = 1000 * linear_regression(times, y).slope
            yield row


if __name__ == "__main__":
    root = Path(sys.argv[1])
    with (root / "rounds.csv").open() as f, (root / "elapsed.csv").open() as g:
        rows = list(trends(list(csv.DictReader(f)), csv.DictReader(g)))
    w = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
