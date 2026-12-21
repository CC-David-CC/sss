"""Descriptive slopes from verified dense_history aggregates."""

import csv
import math
import sys
from statistics import mean


def slopes(rows, width=64):
    if type(width) is not int or width < 1:
        raise ValueError("Invalid width")
    history = {}
    for row in rows:
        seed = int(row["seed"])
        series = history.setdefault(seed, [])
        elapsed = float(row["seconds"])
        hits, fresh, lost, gained, retained = (
            int(row[k]) for k in ("exact", "fresh", "lost", "gained", "retained")
        )
        previous = series[-1][1] if series else 0
        if (
            int(row["round"]) != len(series) + 1
            or not math.isfinite(elapsed)
            or elapsed <= (series[-1][0] if series else 0)
            or not 0 <= fresh <= 168
            or not 0 <= hits <= 675
            or min(lost, gained, retained) < 0
            or lost + retained != previous
            or gained + retained != hits
            or previous + gained > 675
        ):
            raise ValueError("Broken dense trajectory")
        series.append((elapsed, hits, fresh, lost, gained))
    if not history or len({len(v) for v in history.values()}) != 1:
        raise ValueError("Unmatched histories")
    for seed, series in sorted(history.items()):
        if len(series) % width or len(series) < 2 * width:
            raise ValueError("Incomplete comparison")
        for end in range(2 * width, len(series) + 1, width):
            before = series[end - 2 * width : end - width]
            after = series[end - width : end]
            seconds = after[-1][0] - before[-1][0]
            past, current = (mean(r[2] for r in window) for window in (before, after))
            yield {
                "seed": seed,
                "end": end,
                "width": width,
                "seconds": seconds,
                "previous_fresh": past,
                "fresh": current,
                "fresh_gain_per_second": (current - past) / seconds,
                "frozen_net": after[-1][1] - before[-1][1],
                "lost": sum(r[3] for r in after),
                "gained": sum(r[4] for r in after),
            }


if __name__ == "__main__":
    with open(sys.argv[1], newline="") as f:
        records = list(slopes(csv.DictReader(f)))
    writer = csv.DictWriter(
        sys.stdout, fieldnames=list(records[0]), lineterminator="\n"
    )
    writer.writeheader()
    writer.writerows(records)
