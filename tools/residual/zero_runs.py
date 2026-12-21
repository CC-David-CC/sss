"""Detect abrupt losses before observing recovery. Report right censoring."""

import csv
import sys
from pathlib import Path

from sss.suites.ascii_school import SKILLS
from sss.suites.ascii_school.residual_report import require


def events(series, first):
    for n in range(first, len(series) + 1):
        prior, cur = series[n - 1], series[n]
        if prior[0] * 4 < 3 * prior[2] or cur[:2] != (0, 0):
            continue
        # End an episode at the first return to the entry threshold.
        back = next(
            (
                k
                for k in range(n + 1, len(series) + 1)
                if series[k][0] * 4 >= 3 * series[k][2]
            ),
            None,
        )
        yield n, back


def summarize(root, end, span=512):
    require(end > span > 0, "Missing prior round")
    with (root / "skills.csv").open() as f:
        data = {}
        for r in csv.DictReader(f):
            key = int(r["seed"]), r["skill"]
            n = int(r["round"])
            series = data.setdefault(key, {})
            a, b, c = map(int, (r["correct"], r["fresh_correct"], r["cases"]))
            require(
                n not in series
                and c == (35 if key[1] == "needle" else 32)
                and 0 <= a <= c
                and 0 <= b <= 8
                and int(r["fresh_cases"]) == 8,
                "Invalid row",
            )
            series[n] = a, b, c
    require(
        set(data) == {(s, k) for s in range(4201, 4204) for k in SKILLS},
        "Incomplete panel",
    )
    require(
        all(set(d) == set(range(1, end + 1)) for d in data.values()), "Missing history"
    )
    for (s, k), d in sorted(data.items()):
        for n, back in events(d, end - span + 1):
            others = [
                j
                for j in sorted(SKILLS)
                if j != k
                and data[s, j][n][:2] == (0, 0)
                and data[s, j][n - 1][0] * 4 >= 3 * data[s, j][n][2]
            ]
            yield {
                "seed": s,
                "skill": k,
                "onset": n,
                "prior": d[n - 1][0],
                "cases": d[n][2],
                "joint": " ".join(others),
                "rounds_to_recover": back - n if back else "",
                "followup": end - n,
                "first_back": d[back][0] if back else "",
                "fresh_at_return": d[back][1] if back else "",
            }


if __name__ == "__main__":
    rows = list(summarize(Path(sys.argv[1]), int(sys.argv[2])))
    out = csv.DictWriter(
        sys.stdout,
        [
            "seed",
            "skill",
            "onset",
            "prior",
            "cases",
            "joint",
            "rounds_to_recover",
            "followup",
            "first_back",
            "fresh_at_return",
        ],
        lineterminator="\n",
    )
    out.writeheader()
    out.writerows(rows)


def shifts(rows, seed, span=512):
    a, b = [
        {
            int(r["onset"]) % span
            for r in rows
            if int(r["seed"]) == seed and r["skill"] == k
        }
        for k in ("tool_pair", "weather")
    ]
    return [len(a & {(t + i) % span for t in b}) for i in range(span)]
