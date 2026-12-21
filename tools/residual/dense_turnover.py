"""Separate persistently missed frozen questions from changing answers."""

import csv
import gzip
import itertools
import json
import sys
from pathlib import Path

from sss.records import file_sha256
from sss.suites.ascii_school import SKILLS
from sss.suites.ascii_school.residual_report import read, require
from tools.residual.dense_history import HORIZONS
from tools.residual.stage_pairs import SEEDS


def transitions(panel, hits):
    require(
        len(hits) >= 2 and all(h <= panel for h in hits),
        "Unknown question or missing round",
    )
    gained = sum(len(b - a) for a, b in itertools.pairwise(hits))
    lost = sum(len(a - b) for a, b in itertools.pairwise(hits))
    stable = len(set.intersection(*hits))
    never = len(panel - set.union(*hits))
    return {
        "items": len(panel),
        "always": stable,
        "never": never,
        "variable": len(panel) - stable - never,
        "gained": gained,
        "lost": lost,
        "net": gained - lost,
    }


def report(bank, archive, doc, end):
    require(end in HORIZONS, "Invalid end")
    require(
        file_sha256(bank / "manifest.json")
        == "11640f0e2a20f4aaa7096d9aae7b1df73db49c4d618fab740121fcf23cadcef7",
        "Wrong bank",
    )
    src = bank / "validation.jsonl.gz"
    require(
        file_sha256(src) == read(bank / "manifest.json")["sha256"]["validation"],
        "Wrong panel",
    )
    with gzip.open(src) as f:
        labels = {r["id"]: r["skill"] for r in map(json.loads, f)}
    require(
        len(labels) == 675 and set(labels.values()) == set(SKILLS), "Incomplete panel"
    )
    sources = read(doc / "sources.json")
    require([r["seed"] for r in sources] == list(SEEDS), "Incomplete seeds")
    for source in sources:
        seed = source["seed"]
        base = archive / f"dense-{seed}-{end}-v1"
        proof = base / "source.sha256"
        require(file_sha256(proof) == source["manifest"], "Wrong manifest")
        pins = {s[66:]: s[:64] for s in proof.read_text().splitlines()}
        history = []
        for n in range(end - 64, end + 1):
            name = f"r{n:06d}/assessment.json"
            require(file_sha256(base / name) == pins[name], "Changed assessment")
            data = read(base / name)
            row = data["row"]
            h = set(data["passed"])
            require(
                row["round"] == n
                and len(h) == len(data["passed"]) == row["exact"]
                and h <= labels.keys(),
                "Unexpected IDs",
            )
            if history:
                old = history[-1]
                require(
                    (len(old - h), len(h - old), len(h & old))
                    == (row["lost"], row["gained"], row["retained"]),
                    "Transition mismatch",
                )
            history.append(h)
        for skill in sorted(SKILLS):
            panel = {k for k, v in labels.items() if v == skill}
            yield dict(
                seed=seed,
                end=end,
                skill=skill,
                **transitions(panel, [h & panel for h in history]),
            )


if __name__ == "__main__":
    bank, archive, doc, end = sys.argv[1:]
    rows = list(report(Path(bank), Path(archive), Path(doc), int(end)))
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
