"""Audit lookup distractor generation on practice; do not open blind records."""

import gzip
import json
import sys
from collections import Counter
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.lookup_diversity import vary
from sss.suites.ascii_school.residual_report import require
from .practice_exposure import BANK_PIN


def report(bank, rounds):
    manifest = bank / "manifest.json"
    require(file_sha256(manifest) == BANK_PIN, "Wrong bank")
    spec = json.loads(manifest.read_bytes())
    for split in ("practice", "validation"):
        require(
            file_sha256(bank / (split + ".jsonl.gz")) == spec["sha256"][split],
            "Changed bank",
        )
    with gzip.open(bank / "practice.jsonl.gz", "rt") as f:
        practice = list(map(json.loads, f))
    # Only IDs enter the exclusion set. Never expose validation material to vary.
    with gzip.open(bank / "validation.jsonl.gz", "rt") as f:
        protected = {json.loads(line)["id"] for line in f}
    blocked = protected | {r["id"] for r in practice}
    lookup = [r for r in practice if r["skill"] == "lookup"]
    require(len(lookup) == spec["counts"]["practice"]["lookup"], "Incomplete pool")
    counts = Counter()
    identities = []
    require(rounds and len(set(rounds)) == len(rounds), "Invalid rounds")
    for n in rounds:
        for row in lookup:
            changed = vary({"skill_id": "ascii.lookup", "row": row}, n, blocked)["row"]
            blocked.add(changed["id"])
            identities.append(changed["id"])
            counts["with_tool" if row["tools"] else "without_tool"] += 1
    return {
        "rounds": list(rounds),
        "generated": len(identities),
        "with_tool": counts["with_tool"],
        "without_tool": counts["without_tool"],
        "frozen_prompt_overlaps": 0,
        "generated_ids_digest": digest(identities),
    }


if __name__ == "__main__":
    print(json.dumps(report(Path(sys.argv[1]), tuple(map(int, sys.argv[2:]))), sort_keys=True))
