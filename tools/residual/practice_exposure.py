"""Count per-skill practice reuse without opening evaluation or blind records."""

import csv
import gzip
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school import SKILLS
from sss.suites.ascii_school.residual_report import require

BANK_PIN = "11640f0e2a20f4aaa7096d9aae7b1df73db49c4d618fab740121fcf23cadcef7"


def summarize(lessons, selections):
    """Produce counts only; never export lesson identities or examples."""
    pools = Counter(lessons.values())
    seen = defaultdict(Counter)
    by_round = defaultdict(list)
    require(set(pools) == set(SKILLS), "Incomplete practice skills")
    for selection in selections:
        require(
            len(selection) == 2048 and len(set(selection)) == 2048,
            "Unexpected selection",
        )
        totals = Counter()
        for identity in selection:
            require(identity in lessons, "Unknown practice lesson")
            skill = lessons[identity]
            seen[skill][identity] += 1
            totals[skill] += 1
        for skill in pools:
            by_round[skill].append(totals[skill])
    require(selections, "Empty selection history")
    for skill in sorted(pools):
        counts = seen[skill]
        yield {
            "skill": skill,
            "pool": pools[skill],
            "presentations": sum(counts.values()),
            "unique": len(counts),
            "never": pools[skill] - len(counts),
            "min_per_round": min(by_round[skill]),
            "max_per_round": max(by_round[skill]),
            "min_reuse": min(counts.values()) if len(counts) == pools[skill] else 0,
            "max_reuse": max(counts.values(), default=0),
        }


def report(bank, archive, sources, end, width):
    require(type(end) is int and type(width) is int and 0 < width <= end, "Bad window")
    manifest = bank / "manifest.json"
    require(file_sha256(manifest) == BANK_PIN, "Wrong bank")
    spec = json.loads(manifest.read_bytes())
    path = bank / "practice.jsonl.gz"
    require(file_sha256(path) == spec["sha256"]["practice"], "Changed practice")
    lessons = {}
    with gzip.open(path, "rt") as f:
        for line in f:
            row = json.loads(line)
            identity = digest({"skill_id": "ascii." + row["skill"], "row": row})
            require(identity not in lessons, "Duplicate practice lesson")
            lessons[identity] = row["skill"]
    require(Counter(lessons.values()) == spec["counts"]["practice"], "Practice counts")
    source_rows = json.loads(sources.read_bytes())
    require([r["seed"] for r in source_rows] == [4201, 4202, 4203], "Missing seeds")
    for source in source_rows:
        seed = source["seed"]
        root = archive / f"dense-{seed}-{end}-v1"
        proof = root / "source.sha256"
        require(file_sha256(proof) == source["manifest"], "Wrong source manifest")
        lines = proof.read_text().splitlines()
        pins = {line[66:]: line[:64] for line in lines}
        require(len(pins) == len(lines), "Duplicate manifest entry")
        selections = []
        for n in range(end - width + 1, end + 1):
            files = [f"r{n:06d}/{name}.json" for name in ("assessment", "training")]
            for name in files:
                require(name in pins and file_sha256(root / name) == pins[name], "Changed record")
            assessment, training = [json.loads((root / name).read_bytes()) for name in files]
            require(assessment["row"]["round"] == n, "Wrong round")
            require(training["selection"] == digest(assessment["selection"]), "Selection mismatch")
            selections.append(assessment["selection"])
        for row in summarize(lessons, selections):
            yield {"seed": seed, "end": end, "width": width, **row}
        require(file_sha256(proof) == source["manifest"], "Manifest changed")
    require(file_sha256(path) == spec["sha256"]["practice"], "Practice changed")


if __name__ == "__main__":
    bank, archive, sources = map(Path, sys.argv[1:4])
    rows = list(report(bank, archive, sources, int(sys.argv[4]), int(sys.argv[5])))
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
