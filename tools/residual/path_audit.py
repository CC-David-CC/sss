"""Reconstruct only development graph IDs and compare against archived outcomes."""

import csv
import json
import sys
from collections import Counter
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.chat import text
from sss.suites.ascii_school.exercises import group
from sss.suites.ascii_school.residual_report import require
from sss.suites.ascii_school.school import verify
from sss_integration.ascii_head_screen import PIN


def audit(bank, archive):
    require(file_sha256(bank / "manifest.json") == PIN, "Wrong bank")
    manifest = json.loads((bank / "manifest.json").read_bytes())
    pins = json.loads(Path("docs/residual/dense2048/sources.json").read_bytes())
    for p in pins:
        seed = p["seed"]
        root = archive / f"dense-{seed}-2048-v1"
        proof = root / "source.sha256"
        require(file_sha256(proof) == p["manifest"], "Wrong archive")
        hashes = dict(line.split()[::-1] for line in proof.read_text().splitlines())
        for n in range(1665, 2049):
            key = f"r{n:06d}/assessment.json"
            require(file_sha256(root / key) == hashes[key], "Changed assessment")
            a = json.loads((root / key).read_bytes())
            rows = {
                k: ok for k, (skill, ok) in a["fresh"].items() if skill == "path_check"
            }
            require(
                a["row"]["round"] == n
                and len(rows) == 8
                and all(type(v) is bool for v in rows.values()),
                "Invalid outcomes",
            )
            tag = digest([manifest, n, "fresh-v1"]) + "/practice/path_check"
            cases = list(group(tag, 0, 1))
            require(set(rows) == {r["id"] for r in cases}, "Unexpected graph sample")
            hits = Counter()
            totals = Counter()
            for r in cases:
                verify(r)
                answer = text(r["items"][-1])
                kind = answer if answer in ("LOOP", "MISSING") else "value"
                totals[kind] += 1
                hits[kind] += rows[r["id"]]
            require(
                totals == {"value": 4, "LOOP": 2, "MISSING": 2}, "Unexpected balance"
            )
            yield {
                "seed": seed,
                "round": n,
                "hops": 1,
                "value": hits["value"],
                "loop": hits["LOOP"],
                "missing": hits["MISSING"],
                "both": sum(
                    rows[x["id"]] and rows[y["id"]]
                    for x, y in zip(cases[:4], cases[4:], strict=True)
                ),
            }


if __name__ == "__main__":
    rows = list(audit(*map(Path, sys.argv[1:])))
    require(len(rows) == 1152, "Missing rounds")
    w = csv.DictWriter(sys.stdout, list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
