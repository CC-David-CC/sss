"""Describe consecutive 64-round windows from verified dense reports."""

import csv
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

from sss.suites.ascii_school import SKILLS

from .dense_history import HORIZONS
from .stage_pairs import SEEDS, require, write


def summary(rows, end, *, width=64):
    require(type(width) is int and 1 <= width <= end // 2, "Invalid width")
    require(type(end) is int and end in HORIZONS, "Unknown horizon")
    cells = defaultdict(dict)
    for r in rows:
        n = int(r["round"])
        if n <= end - 2 * width:
            continue
        seed = int(r["seed"])
        skill = r["skill"]
        key = (seed, skill)
        require(
            seed in SEEDS and skill in SKILLS and n <= end and n not in cells[key],
            "Unexpected observation",
        )
        require(
            int(r["fresh_cases"]) == 8
            and int(r["practice_cases"]) == 8
            and int(r["cases"]) > 0,
            "Invalid denominator",
        )
        for prefix in ("", "practice_", "fresh_"):
            require(
                0 <= int(r[prefix + "correct"]) <= int(r[prefix + "cases"]),
                "Invalid score",
            )
        cells[key][n] = r
    for skill in sorted(SKILLS):
        for seed in SEEDS:
            group = cells[seed, skill]
            require(
                sorted(group) == list(range(end - 2 * width + 1, end + 1))
                and len({r["cases"] for r in group.values()}) == 1,
                "Incomplete window",
            )
            result = {"seed": seed, "skill": skill, "end": end}
            for name, prefix in [
                ("fresh", "fresh_"),
                ("frozen", ""),
                ("familiar", "practice_"),
            ]:
                old, new = [
                    sum(
                        int(group[n][prefix + "correct"])
                        for n in range(last - width + 1, last + 1)
                    )
                    for last in (end - width, end)
                ]
                size = width * int(group[end][prefix + "cases"])
                result[name + "_denominator"] = size
                result[name + "_prior"] = old
                result[name + "_current"] = new
                result[name + "_gain_pp"] = 100 * (new - old) / size
            yield result


if __name__ == "__main__":
    source, dest, end = sys.argv[1:]
    require(not Path(dest).exists(), "Use fresh destination")
    with Path(source).open() as f:
        records = list(summary(csv.DictReader(f), int(end)))
    write(Path(dest), records)
    for skill in sorted(SKILLS):
        g = [r for r in records if r["skill"] == skill]
        print(
            skill,
            *[
                round(mean(r[k + "_gain_pp"] for r in g), 2)
                for k in ("fresh", "frozen", "familiar")
            ],
            [r["fresh_current"] - r["fresh_prior"] for r in g],
        )
