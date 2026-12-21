"""Evaluate one constant supervised transcript per skill on verified fresh probes."""

import gzip
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.residual_report import read, require
from sss.suites.ascii_school.results_matrix import write
from sss.suites.ascii_school.school import SKILLS, stream, verify


def labels(row):
    ids, mask = verify(row)
    return bytes(i for i, m in zip(ids, mask, strict=True) if m)


def constants(bank):
    manifest = read(bank / "manifest.json")
    source = bank / "practice.jsonl.gz"
    require(file_sha256(source) == manifest["sha256"]["practice"], "Practice changed")
    counts = defaultdict(Counter)
    with gzip.open(source) as f:
        for row in map(json.loads, f):
            counts[row["skill"]][labels(row)] += 1
    require(set(counts) == set(SKILLS), "Incomplete practice")
    return {k: min(c, key=lambda a: (-c[a], a)) for k, c in counts.items()}


def measure(bank, folder):
    require(
        file_sha256(bank / "manifest.json")
        == "11640f0e2a20f4aaa7096d9aae7b1df73db49c4d618fab740121fcf23cadcef7",
        "Wrong bank",
    )
    manifest = read(bank / "manifest.json")
    modes = constants(bank)
    for i in range(1, 9):
        key = digest([manifest, i, "fresh-v1"])
        panel = read(folder / f"r{i:06d}/assessment.json")["fresh"]
        found = set()
        scores = Counter()
        for split, row in stream(key, (32, 8, 8)):
            if split != "practice":
                break
            rid = row["id"]
            if rid not in panel:
                continue
            k = row["skill"]
            require(panel[rid][0] == k and rid not in found, "Panel mismatch")
            found.add(rid)
            scores[k] += int(labels(row) == modes[k])
        require(
            found == set(panel)
            and Counter(v[0] for v in panel.values())
            == Counter({s: 8 for s in SKILLS}),
            "Missing probes",
        )
        for k in sorted(SKILLS):
            yield {
                "round": i,
                "skill": k,
                "correct": scores[k],
                "total": 8,
                "panel": digest(sorted(found)),
            }


if __name__ == "__main__":
    bank, folder, out = map(Path, sys.argv[1:])
    require(not out.exists(), "Use fresh destination")
    records = list(measure(bank, folder))
    write(out, records)
    print([sum(r["correct"] for r in records if r["round"] == n) for n in range(1, 9)])
    print(
        {
            k: sum(r["correct"] for r in records if r["round"] >= 5 and r["skill"] == k)
            for k in SKILLS
        }
    )
