"""Recompute the published round-3072 claims from public aggregates only."""

import csv
from itertools import groupby
import json
from pathlib import Path

from sss.suites.ascii_school import SKILLS
from sss.suites.ascii_school.precision_path import SEEDS
from sss.suites.ascii_school.residual_report import require


REPORT = Path(__file__).resolve().parents[2] / "docs/residual/dense3072"
END = 3072
WIDTH = 64


def key(row):
    return int(row["seed"]), int(row["round"])


def check_group(rows, totals):
    """Reconcile all 21 skills, keeping a missing familiar panel distinct from zero."""
    seen = set()
    scores = [0, 0, 0]
    familiar = totals["familiar"] != ""
    for row in rows:
        skill = row["skill"]
        require(skill in SKILLS and skill not in seen, "Unknown or duplicate skill")
        seen.add(skill)
        limits = (35 if skill == "needle" else 32, 8, 8)
        for i, prefix in enumerate(("", "fresh_", "practice_")):
            value, size = row[prefix + "correct"], row[prefix + "cases"]
            if i == 2 and not familiar:
                require(value == size == "", "Unexpected familiar panel")
                continue
            require(int(size) == limits[i] and 0 <= int(value) <= int(size),
                    "Invalid denominator or score")
            scores[i] += int(value)
    require(seen == set(SKILLS), "Incomplete skill panel")
    expected = [int(totals["exact"]), int(totals["fresh"]), int(totals["familiar"] or 0)]
    require(scores == expected, "Skill sums disagree with round totals")


def check_replay(records):
    groups = {}
    for row in records:
        identity = (row["seed"], row["tool"])
        require(type(row["tool"]) is bool and row["seed"] in SEEDS
                and row["end"] == END and row["tables"] == 48
                and identity not in groups, "Unexpected replay group")
        require(all(type(row[k]) is int for k in ("constant", "all_exact", "exact", "first"))
                and 0 <= row["constant"] <= 48 and 0 <= row["all_exact"] <= 48
                and 0 <= 6 * row["all_exact"] <= row["exact"] <= row["first"] <= 288,
                "Invalid replay count")
        groups[identity] = row
    require(len(groups) == 2 * len(SEEDS), "Missing replay group")
    return {
        "constant_initial_no_tool": sum(groups[s, False]["constant"] for s in SEEDS),
        "constant_initial_with_tool": sum(groups[s, True]["constant"] for s in SEEDS),
        "tables_per_condition": len(SEEDS) * 48,
        "all_six_correct_both_conditions_total": sum(r["all_exact"] for r in groups.values()),
    }


def audit(folder=REPORT):
    rounds = {}
    previous = dict.fromkeys(SEEDS, 0)
    with (folder / "rounds.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            seed, n = key(row)
            require(seed in SEEDS and n == previous[seed] + 1 and n <= END,
                    "Duplicate, missing or out-of-order round")
            previous[seed] = n
            last = int(rounds[seed, n - 1]["exact"]) if n > 1 else 0
            retained, gains, losses = (int(row[k]) for k in ("retained", "gained", "lost"))
            require(min(retained, gains, losses) >= 0 and retained + losses == last
                    and retained + gains == int(row["exact"]), "Inconsistent turnover")
            rounds[seed, n] = row
    require(all(n == END for n in previous.values()), "Incomplete study")
    checked = set()
    lookup = [0, 0, 0]
    with (folder / "skills.csv").open(newline="") as stream:
        for identity, group in groupby(csv.DictReader(stream), key):
            require(identity in rounds and identity not in checked, "Unexpected skill group")
            checked.add(identity)
            rows = list(group)
            check_group(rows, rounds[identity])
            if identity[1] > END - WIDTH:
                item = next(r for r in rows if r["skill"] == "lookup")
                lookup[0] += int(item["fresh_correct"])
                lookup[1] += int(item["practice_correct"])
                lookup[2] += int(item["fresh_cases"])
    require(checked == rounds.keys(), "Missing skill group")

    def window(end):
        return [rounds[s, n] for s in SEEDS for n in range(end - WIDTH + 1, end + 1)]

    latest = window(END)
    fresh = sum(int(r["fresh"]) for r in latest)
    prior = sum(int(r["fresh"]) for r in window(END - WIDTH))
    with (folder / "lookup.jsonl").open() as stream:
        replay = check_replay(json.loads(line) for line in stream)
    return {
        "seed_rounds": len(rounds),
        "skill_rows": len(checked) * len(SKILLS),
        "previous_fresh_per_168": round(prior / len(latest), 2),
        "latest_fresh_per_168": round(fresh / len(latest), 2),
        "latest_fresh_percent": round(100 * fresh / (168 * len(latest)), 2),
        "frozen_gains": sum(int(r["gained"]) for r in latest),
        "frozen_losses": sum(int(r["lost"]) for r in latest),
        "lookup_fresh": lookup[0],
        "lookup_familiar": lookup[1],
        "lookup_cases_per_panel": lookup[2],
        "replay": replay,
    }


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
