"""Decompose a matched dense window's elapsed learning rate into skill contributions."""

import csv
import sys
from math import isclose, isfinite
from pathlib import Path

from sss.suites.ascii_school import SKILLS

from .dense_history import HORIZONS
from .stage_pairs import SEEDS, require, write


def contributions(windows, timers, end):
    require(type(end) is int and end in HORIZONS and end > 512, "Invalid end")
    cells = {}
    for r in windows:
        key = int(r["seed"]), r["skill"]
        require(
            int(r["end"]) == end
            and key not in cells
            and key[0] in SEEDS
            and key[1] in SKILLS,
            "Unexpected skill",
        )
        a, b = int(r["fresh_prior"]), int(r["fresh_current"])
        require(
            int(r["fresh_denominator"]) == 512 and 0 <= a <= 512 and 0 <= b <= 512,
            "Invalid coverage",
        )
        cells[key] = (a, b)
    seen = set()
    for t in timers:
        if int(t["end"]) != end:
            continue
        s = int(t["seed"])
        dt = float(t["runner_seconds"])
        require(
            s in SEEDS
            and s not in seen
            and isfinite(dt)
            and dt > 0
            and int(t["width"]) == 64,
            "Bad timer",
        )
        seen.add(s)
        require(all((s, k) in cells for k in SKILLS), "Missing skill")
        a, b = [sum(cells[s, k][j] for k in SKILLS) / 64 for j in (0, 1)]
        require(
            a == float(t["previous_fresh"])
            and b == float(t["fresh"])
            and isclose(
                (b - a) / dt, float(t["fresh_gain_per_runner_second"]), abs_tol=1e-14
            ),
            "Mismatched panels",
        )
        for k in sorted(SKILLS):
            x, y = cells[s, k]
            yield {
                "seed": s,
                "end": end,
                "skill": k,
                "prior_hits": x,
                "current_hits": y,
                "attempts": 512,
                "misses": 512 - y,
                "runner_seconds": dt,
                "answers_per_second": (y - x) / 64 / dt,
            }
    require(seen == set(SEEDS), "Missing timer")


if __name__ == "__main__":
    d = Path(sys.argv[1])
    with (d / "windows.csv").open() as w, (d / "elapsed.csv").open() as t:
        rows = list(
            contributions(csv.DictReader(w), csv.DictReader(t), int(sys.argv[2]))
        )
    write(Path(sys.argv[3]), rows)
