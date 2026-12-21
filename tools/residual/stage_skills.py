"""Matched fresh hits and frozen counts by skill. Publish no item identifiers."""

import sys
from collections import Counter
from pathlib import Path

from sss.suites.ascii_school.school import SKILLS

from .stage_pairs import SEEDS, read, require, summarize, write


def pairs(a, b):
    require(a.keys() == b.keys(), "Different probes")
    counts = Counter()
    for key, (skill, x) in a.items():
        label, y = b[key]
        require(
            label == skill and skill in SKILLS and type(x) is type(y) is bool,
            "Invalid label",
        )
        counts[skill, x, y] += 1
    require(
        Counter(v[0] for v in a.values()) == Counter(dict.fromkeys(SKILLS, 8)),
        "Unbalanced panel",
    )
    return counts


def collect(root, items, end):
    from .path_receipt import snapshot

    list(summarize(items, end))
    data = {}
    for item in items:
        seed, arm = item["seed"], item["arm"]
        d = root / f"transfer-v2-{end}" / f"{seed}-{arm}-quarter-q4"
        require(snapshot(d) == item["archive"], "Archive mismatch")
        for r in item["rounds"]:
            n = r["round"]
            a = read(d / f"r{n:06d}/assessment.json")
            require(
                a["scores"] == r["skills"]
                and all(r[k] == v for k, v in a["row"].items())
                and sum(v[1] for v in a["fresh"].values()) == r["fresh"],
                "Receipt mismatch",
            )
            data[seed, arm, n] = a
        require(snapshot(d) == item["archive"], "Changed archive")
    for seed in SEEDS:
        for arm in ("jump", "ladder"):
            if (seed, "stay", end) not in data or (seed, arm, end) not in data:
                continue
            for n in range(end - 15, end + 1):
                left, right = data[seed, "stay", n], data[seed, arm, n]
                counts = pairs(left["fresh"], right["fresh"])
                for skill in sorted(SKILLS):
                    p, q = (a["scores"]["ascii." + skill] for a in (left, right))
                    require(p["total"] == q["total"], "Frozen support changed")
                    yield {
                        "seed": seed,
                        "arm": arm,
                        "round": n,
                        "skill": skill,
                        "stay_only": counts[skill, True, False],
                        "arm_only": counts[skill, False, True],
                        "both": counts[skill, True, True],
                        "neither": counts[skill, False, False],
                        "frozen_stay": p["passed"],
                        "frozen_arm": q["passed"],
                        "frozen_total": p["total"],
                    }


if __name__ == "__main__":
    root, folder, dest = map(Path, sys.argv[1:4])
    end = int(sys.argv[4])
    require(
        end in (272, 288, 304) and not dest.exists(),
        "New destination and valid stage required",
    )
    items = [read(p) for p in folder.glob(f"stage-*-{end}.json")]
    records = list(collect(root, items, end))
    require(bool(records), "No pairs")
    write(dest, records)
