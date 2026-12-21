"""Compare sustained frozen coverage with fresh learning over matched runner time."""

import csv
import math
import sys
from pathlib import Path
from statistics import linear_regression, mean

from sss.suites.ascii_school import SKILLS


def coverage(rows, seed, end, timer):
    by = {}
    for r in rows:
        if int(r["seed"]) != seed:
            continue
        name = r["skill"]
        total = int(r["items"])
        counts = [int(r[k]) for k in ("always", "variable", "never")]
        if (
            name in by
            or int(r["end"]) != end
            or min(counts) < 0
            or sum(counts) != total
            or total != (35 if name == "needle" else 32)
        ):
            raise ValueError("Invalid coverage")
        by[name] = r
    if set(by) != set(SKILLS) or any(
        sum(int(r[k]) for r in by.values()) != int(timer[k]) for k in ("gained", "lost")
    ):
        raise ValueError("Missing skills or inconsistent turnover")
    return {
        k: sum(int(r[k]) for r in by.values()) for k in ("always", "variable", "never")
    }


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def study(root):
    timers = read(root / "dense2048/elapsed.csv")
    for seed in (4201, 4202, 4203):
        for end in (1536, 2048):
            elapsed = 0
            times = []
            series = []
            for e in range(end - 448, end + 1, 64):
                (t,) = [
                    r for r in timers if int(r["seed"]) == seed and int(r["end"]) == e
                ]
                dt = float(t["runner_seconds"])
                if int(t["width"]) != 64 or not math.isfinite(dt) or dt <= 0:
                    raise ValueError("Bad timer")
                times.append(elapsed + dt / 2)
                elapsed += dt
                series.append(
                    dict(
                        fresh=float(t["fresh"]),
                        **coverage(read(root / f"dense{e}/turnover.csv"), seed, e, t),
                    )
                )
            out = {"seed": seed, "end": end, "runner_seconds": elapsed}
            for k in series[0]:
                v = [r[k] for r in series]
                out[k] = mean(v)
                out[k + "_per_1000s"] = 1000 * linear_regression(times, v).slope
            yield out


if __name__ == "__main__":
    rows = list(study(Path(sys.argv[1])))
    w = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
