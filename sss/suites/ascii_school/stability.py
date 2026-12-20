"""Track repeated success on identical validation prompts. No blind data."""

import argparse
from collections import Counter
import gzip
import json
from pathlib import Path
from sss.records import file_sha256
from . import SKILLS
from .plateau import read_run


def validation(bank):
    manifest = json.loads((bank / "manifest.json").read_bytes())
    file = bank / "validation.jsonl.gz"
    if file_sha256(file) != manifest["sha256"]["validation"]:
        raise ValueError("Frozen file changed")
    with gzip.open(file, "rb") as f:
        rows = [json.loads(line) for line in f]
    cases = {r["id"]: r["skill"] for r in rows}
    if len(cases) != len(rows) or Counter(cases.values()) != {
        k: (35 if k == "needle" else 32) for k in SKILLS
    }:
        raise ValueError("Invalid validation distribution")
    return cases


def summarize(universe, prior, current):
    if not current or not prior or any(not r <= universe for r in prior + current):
        raise ValueError("Invalid observation window")
    old = set.intersection(*prior)
    kept = set.intersection(*current)
    seen = set.union(*current)
    return dict(
        total=len(universe),
        last=len(current[-1]),
        always=len(kept),
        never=len(universe - seen),
        intermittent=len(seen - kept),
        newly_stable=len(kept - old),
        previously_stable=len(old),
        stable_both=len(old & kept),
        stable_to_absent=len(old - seen),
    )


def report(folder, cases, limit, width=16):
    if width < 1 or limit < 2 * width:
        raise ValueError("Two complete windows required")
    _, rows = read_run(folder, limit)
    groups = {k: {i for i, s in cases.items() if s == k} for k in SKILLS}
    groups["overall"] = set(cases)
    series = []
    for i in range(limit - 2 * width + 1, limit + 1):
        record = json.loads((folder / f"r{i:06d}" / "assessment.json").read_bytes())
        passed = set(record["passed"])
        if (
            len(passed) != len(record["passed"])
            or not passed <= cases.keys()
            or any(
                len(passed & ids) != rows[i - 1]["skills"]["ascii." + k]
                for k, ids in groups.items()
                if k != "overall"
            )
        ):
            raise ValueError("Frozen skill assignments disagree")
        series.append(passed)
    summary = {}
    for k, ids in groups.items():
        scoped = [v & ids for v in series]
        summary[k] = summarize(ids, scoped[:width], scoped[width:])
    return dict(
        round=limit, width=width, candidate=rows[-1]["candidate"], scores=summary
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("bank", type=Path)
    p.add_argument("folder", type=Path)
    p.add_argument("limits", nargs="+", type=int)
    p.add_argument("--width", type=int, default=16)
    args = p.parse_args()
    cases = validation(args.bank)
    print(json.dumps([report(args.folder, cases, n, args.width) for n in args.limits]))
