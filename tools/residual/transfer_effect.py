"""Compare the two verified short-transfer exports within each seed."""

import csv
import sys
from pathlib import Path

from sss.suites.ascii_school.residual_report import require


def effects(rows):
    table = {}
    for r in rows:
        arm, rate, sums = r["treatment"].split("-")
        seed = int(r["seed"])
        key = seed, arm, rate
        require(key not in table and sums == "q4", "Duplicate or wrong sum")
        require(
            rate in ("sixteenth", "quarter")
            and float(r["rate"]) == 0.00055 / (16 if rate == "sixteenth" else 4),
            "Invalid rate",
        )
        table[key] = r
    result = []
    for seed in (4201, 4202, 4203):
        group = [
            table.get((seed, arm, rate))
            for arm in ("stay", "jump")
            for rate in ("sixteenth", "quarter")
        ]
        require(all(group), "Missing pair")
        for field in ("implementation", "matching", "parent", "parent_fresh"):
            require(
                group[0][field] and len({r[field] for r in group}) == 1,
                "Unmatched " + field,
            )
        for metric in ("fresh", "frozen", "lost", "first", "gain_per_second"):
            a, b, c, d = (float(r[metric]) for r in group)
            result.append((seed, metric, a - b, c - d, (c - d) - (a - b)))
    require(len(table) == 12, "Extra run")
    return result


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    rows = []
    for name in ("116.csv", "117.csv"):
        with (folder / name).open() as f:
            rows.extend(csv.DictReader(f))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        [
            "seed",
            "metric",
            "stay_low_minus_quarter",
            "jump_low_minus_quarter",
            "interaction",
        ]
    )
    writer.writerows(effects(rows))
