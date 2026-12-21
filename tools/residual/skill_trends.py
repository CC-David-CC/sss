"""Decompose long-run learning speed into matched per-skill contributions."""

import csv
import math
import sys
from pathlib import Path
from statistics import linear_regression

from .long_speed import trends
from .skill_speed import SEEDS, SKILLS, require


def read(root, name):
    with (root / (name + ".csv")).open() as f:
        return list(csv.DictReader(f))


def unpack(rows, end):
    cells = {}
    for r in rows:
        n = int(r["round"])
        if n <= end - 384:
            continue
        s, k = int(r["seed"]), r["skill"]
        key = s, k, n
        require(
            n <= end and s in SEEDS and k in SKILLS and key not in cells,
            "Bad skill key",
        )
        a, b, c = int(r["fresh_correct"]), int(r["correct"]), int(r["practice_correct"])
        require(
            int(r["fresh_cases"]) == int(r["practice_cases"]) == 8
            and int(r["cases"]) == (35 if k == "needle" else 32)
            and 0 <= a <= 8
            and 0 <= b <= int(r["cases"])
            and 0 <= c <= 8,
            "Invalid panel",
        )
        cells[key] = a, b, c
    require(len(cells) == len(SKILLS) * len(SEEDS) * 384, "Incomplete panel")
    return cells


def project(times, hits):
    require(
        len(times) == len(hits) == 6 and all(math.isfinite(x) and x > 0 for x in times),
        "Bad block",
    )
    mid = [sum(times[:i]) + t / 2 for i, t in enumerate(times)]
    return 1000 * linear_regression(mid, [h / 64 for h in hits]).slope


def explain(root):
    rounds = read(root, "rounds")
    end = max(int(r["round"]) for r in rounds)
    timers = read(root, "elapsed")
    refs = {r["seed"]: r for r in trends(rounds, timers) if r["end"] == end}
    cells = unpack(read(root, "skills"), end)
    for r in rounds:
        s, n = int(r["seed"]), int(r["round"])
        if n > end - 384:
            require(
                tuple(sum(cells[s, k, n][i] for k in SKILLS) for i in range(3))
                == tuple(int(r[key]) for key in ("fresh", "exact", "familiar")),
                "Wrong totals",
            )
    for seed in SEEDS:
        dt = {
            int(t["end"]): float(t["runner_seconds"])
            for t in timers
            if int(t["seed"]) == seed
        }
        stops = range(end - 320, end + 1, 64)
        times = [dt[n] for n in stops]
        output = []
        for skill in sorted(SKILLS):
            item = {
                "seed": seed,
                "skill": skill,
                "start": end - 383,
                "end": end,
                "runner_seconds": sum(times),
            }
            for i, name in enumerate(("fresh", "frozen", "familiar")):
                hits = [
                    sum(cells[seed, skill, j][i] for j in range(n - 63, n + 1))
                    for n in stops
                ]
                item[name + "_hits"] = sum(hits)
                item[name + "_attempts"] = 384 * (
                    (35 if skill == "needle" else 32) if i == 1 else 8
                )
                item[name + "_per_1000s"] = project(times, hits)
            output.append(item)
        for key in ("fresh_per_1000s", "frozen_per_1000s", "runner_seconds"):
            value = (
                sum(r[key] for r in output) if key != "runner_seconds" else sum(times)
            )
            require(
                math.isclose(value, refs[seed][key], abs_tol=1e-10), "Slope mismatch"
            )
        yield from output


if __name__ == "__main__":
    rows = list(explain(Path(sys.argv[1])))
    w = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
