"""Reduce audited fork archives to per-skill counts and elapsed seconds."""

import csv
import json
import sys
from datetime import datetime
from pathlib import Path


def check(ok):
    if not ok:
        raise ValueError("Incomplete or inconsistent paired screen")


def reduce_seed(root, seed):
    logs = root / "logs"
    arms = ("control", "query")
    times = dict.fromkeys(arms, 0)
    observed = {}
    for stage, end in (("a", 769), ("b", 784)):
        active = None
        seen = set()
        for line in (logs / f"sss-needle{seed}{stage}.log").read_text().splitlines():
            if line.startswith(("START ", "DONE ")):
                kind, s, mode, r, date = line.split(maxsplit=4)
                check(int(s) == seed and int(r) == end and mode in arms)
                t = datetime.strptime(date, "%a %b %d %I:%M:%S %p UTC %Y")
                if kind == "START":
                    check(active is None and mode not in seen)
                    active = mode
                    start = t
                else:
                    check(active == mode and t > start)
                    times[mode] += (t - start).total_seconds()
                    active = None
                    seen.add(mode)
            elif line.startswith("METRIC "):
                row = json.loads(line[7:])
                key = (active, row["round"])
                check(
                    active in arms
                    and key not in observed
                    and (row["round"] == 769) == (stage == "a")
                )
                observed[key] = row
        check(active is None and seen == set(arms))
    with (logs / f"{seed}-784.csv").open() as f:
        rows = list(csv.DictReader(f))
    check(len(rows) == 16 and len(observed) == 32)
    for mode in arms:
        skills = {}
        for n, row in enumerate(rows, 769):
            check(int(row["round"]) == n and int(row["seed"]) == seed)
            data = json.loads(
                (root / f"output/{seed}-{mode}/r{n:06}/assessment.json").read_text()
            )
            check(observed[mode, n] == data["row"])
            for k, v in row.items():
                if k.startswith(mode + "_") and k[len(mode) + 1 :] in data["row"]:
                    check(float(v) == data["row"][k[len(mode) + 1 :]])
            counts = {}
            for skill, ok in data["fresh"].values():
                check(type(ok) is bool)
                counts.setdefault(skill, []).append(ok)
            check(len(counts) == 21 and all(len(v) == 8 for v in counts.values()))
            check(sum(map(sum, counts.values())) == data["row"]["fresh"])
            for k, v in counts.items():
                skills.setdefault(k, []).append(sum(v))
        for k, v in sorted(skills.items()):
            check(len(v) == 16)
            yield seed, mode, int(times[mode]), k, sum(v), 128
        yield (
            seed,
            mode,
            int(times[mode]),
            "ALL",
            sum(int(r[mode + "_fresh"]) for r in rows),
            2688,
        )


if __name__ == "__main__":
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["seed", "mode", "wall_seconds", "skill", "correct", "attempts"])
    for seed in map(int, sys.argv[2:]):
        w.writerows(
            list(reduce_seed(Path(sys.argv[1]) / f"needle-{seed}-784-v1", seed))
        )
