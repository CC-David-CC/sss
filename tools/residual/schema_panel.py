"""Validate scheduled tool replay against the published official assessment."""

import csv
import json
import sys

from .stage_pairs import SEEDS, require

SKILLS = ("weather", "tool_box", "tool_pair")


def panel(replay, skills, end):
    expected = {(s, k) for s in SEEDS for k in SKILLS}
    scores = {}
    for r in skills:
        if int(r["round"]) != end or r["skill"] not in SKILLS:
            continue
        key = int(r["seed"]), r["skill"]
        require(
            key in expected
            and key not in scores
            and int(r["cases"]) == 32
            and 0 <= int(r["correct"]) <= 32,
            "Bad official score",
        )
        scores[key] = int(r["correct"])
    require(set(scores) == expected, "Missing score")
    rows = []
    for r in replay:
        key = r["seed"], r["skill"]
        require(key in expected and r["end"] == end, "Unexpected replay")
        expected.remove(key)

        def total(d):
            require(
                all(type(v) is int and v >= 0 for v in d.values())
                and sum(d.values()) == 32,
                "Incomplete count",
            )

        total(r["outcomes"])
        raw = r["outcomes"].get("exact", 0)
        row = {
            "end": end,
            "seed": key[0],
            "skill": key[1],
            "cases": 32,
            "official": scores[key],
            "raw": raw,
        }
        for k in ("schema_key", "opening", "envelope"):
            d = r[k]
            total(d)
            require(
                set(d) <= {"unchanged", "rescued", "failed"}
                and d.get("unchanged", 0) == raw,
                "Inconsistent policy",
            )
            row[k] = raw + d.get("rescued", 0)
        rows.append(row)
    require(not expected, "Missing replay")
    return rows


if __name__ == "__main__":
    with open(sys.argv[1]) as f, open(sys.argv[2]) as g:
        rows = panel(json.load(f)["replay"], csv.DictReader(g), int(sys.argv[3]))
    w = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
