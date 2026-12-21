"""Time to repeated fresh accuracy on the matched uniform scratch trajectories."""

import sys
from math import isfinite
from pathlib import Path
from statistics import median

from sss.suites.ascii_school.residual_report import require
from sss.suites.ascii_school.results_matrix import write
from sss.suites.ascii_school.scratch_windows import (
    LOW,
    Q3,
    Q4,
    SEEDS,
    read_rows,
    review,
)


def crossing(rows, target):
    counts = [0]
    times = [0.0]
    for i, r in enumerate(rows, 1):
        n = int(r["fresh"])
        t = float(r["seconds"])
        require(
            int(r["round"]) == i and 0 <= n <= 168 and isfinite(t) and t > times[-1],
            "Invalid history",
        )
        counts.append(counts[-1] + n)
        times.append(t)
    ok = [
        100 * (counts[i] - counts[i - 16]) >= target * 168 * 16
        for i in range(16, len(counts))
    ]
    for j in range(16, len(ok)):
        if ok[j] and ok[j - 16]:
            return {
                "round": j + 16,
                "seconds": times[j + 16],
                "slipped": not all(ok[j + 1 :]),
            }
    return {"round": None, "seconds": None, "slipped": None}


def build(root):
    for folder, modes in [("low256", LOW), ("q3-256", Q3), ("q4-start256", Q4)]:
        src = root / folder
        review(src, modes)
        for m in ("bf16", *modes) if modes == LOW else modes:
            path = root / "uniform256" if m == "bf16" else src / m
            raw = read_rows(path / "rounds.csv")
            for target in (40, 50, 60):
                group = []
                for seed in SEEDS:
                    rows = [r for r in raw if int(r["seed"]) == seed]
                    require(len(rows) == 256, "Incomplete trajectory")
                    hit = crossing(rows, target)
                    group.append(hit)
                    yield dict(method=m, target=target, seed=seed, **hit)
                complete = [r["seconds"] for r in group if r["seconds"] is not None]
                print(
                    m,
                    target,
                    len(complete),
                    round(median(complete), 1) if len(complete) == 3 else "-",
                    sum(r["slipped"] is True for r in group),
                )


if __name__ == "__main__":
    out = Path(sys.argv[1])
    require(not out.exists(), "Use fresh output")
    write(out, list(build(Path("docs/benchmarks"))))
