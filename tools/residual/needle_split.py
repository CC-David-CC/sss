"""Separate missing-key answers from retrieval without altering historical scores."""

import argparse
import csv
import gzip
import json
from collections import Counter
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.chat import text
from sss.suites.ascii_school.exercises import memory
from sss.suites.ascii_school.residual_report import read, require
from sss.suites.ascii_school.results_matrix import write
from tools.residual.dense_history import HORIZONS


def tally(records, positions):
    counts = Counter()
    for key, ok in records.items():
        require(key in positions and type(ok) is bool, "Unrecognized needle")
        kind = "absent" if positions[key] == "absent" else "present"
        counts[kind] += 1
        counts[kind + "_correct"] += int(ok)
        if kind == "present":
            counts[positions[key]] += 1
            counts[positions[key] + "_correct"] += int(ok)
    return counts


def run(bank, archives, end=512, report=None):
    require(type(end) is int and end in HORIZONS, "Unexpected horizon")
    require(
        file_sha256(bank / "manifest.json")
        == "11640f0e2a20f4aaa7096d9aae7b1df73db49c4d618fab740121fcf23cadcef7",
        "Wrong bank",
    )
    manifest = read(bank / "manifest.json")
    for split in ("practice", "validation"):
        path = bank / (split + ".jsonl.gz")
        require(file_sha256(path) == manifest["sha256"][split], "Invalid panel")
        locations = Counter()
        with gzip.open(path) as f:
            for r in map(json.loads, f):
                if r["skill"] != "needle":
                    continue
                _, *lines, _, q = text(r["items"][0]).split("\n")
                require(len(lines) == 14, "Unexpected layout")
                key = q.split()[1][:-1]
                locations[
                    next(
                        (
                            i + 1
                            for i, line in enumerate(lines)
                            if line.startswith(key + "=")
                        ),
                        0,
                    )
                ] += 1
        print(split, sorted(locations.items()))
    doc = report or Path(f"docs/residual/dense{end}")
    with (doc / "skills.csv").open() as f:
        known = {
            (int(r["seed"]), int(r["round"])): r
            for r in csv.DictReader(f)
            if r["skill"] == "needle"
        }
    src = bank / "validation.jsonl.gz"
    require(file_sha256(src) == manifest["sha256"]["validation"], "Wrong panel")
    with gzip.open(src) as f:
        frozen = {
            r["id"]: r["position"] for r in map(json.loads, f) if r["skill"] == "needle"
        }
    require(len(frozen) == 35, "Incomplete validation")
    fresh = {}
    for i in range(1, end + 1):
        tag = digest([manifest, i, "fresh-v1"])
        fresh[i] = {
            r["id"]: r["position"] for r in memory(512, 5, tag + "/practice/needle")
        }
    sources = read(doc / "sources.json")
    require(
        [p["seed"] for p in sources] == [4201, 4202, 4203] and len(known) == 3 * end,
        "Incomplete seed coverage",
    )
    for parent in sources:
        seed = parent["seed"]
        base = archives / f"dense-{seed}-{end}-v1"
        proof = base / "source.sha256"
        require(file_sha256(proof) == parent["manifest"], "Wrong archive")
        pins = {s[66:]: s[:64] for s in proof.read_text().splitlines()}
        for i in range(1, end + 1):
            name = f"r{i:06d}/assessment.json"
            require(file_sha256(base / name) == pins[name], "Changed assessment")
            record = read(base / name)
            passed = set(record["passed"])
            for split, panel, answers, col in [
                (
                    "fresh",
                    fresh[i],
                    {k: v for k, (s, v) in record["fresh"].items() if s == "needle"},
                    "fresh_correct",
                ),
                ("frozen", frozen, {k: k in passed for k in frozen}, "correct"),
            ]:
                require(
                    len(answers) == (8 if split == "fresh" else 35)
                    and sum(answers.values()) == int(known[seed, i][col]),
                    "Changed score",
                )
                c = tally(answers, panel)
                yield dict(
                    seed=seed,
                    round=i,
                    split=split,
                    **{
                        k: c[k]
                        for k in [
                            "present",
                            "present_correct",
                            "absent",
                            "absent_correct",
                            "early",
                            "early_correct",
                            "middle",
                            "middle_correct",
                            "late",
                            "late_correct",
                        ]
                    },
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("bank", "archives", "dst"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--end", type=int, default=512)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    dst = args.dst
    require(not dst.exists(), "New output only")
    rows = list(run(args.bank, args.archives, args.end, args.report))
    for split in ("fresh", "frozen"):
        for start in (1, args.end - 31):
            group = [r for r in rows if r["split"] == split and r["round"] >= start]
            print(
                split,
                start,
                [
                    (sum(r[k + "_correct"] for r in group), sum(r[k] for r in group))
                    for k in ("present", "absent")
                ],
            )
    write(dst, rows)
