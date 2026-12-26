"""Audit completed T3 observations without opening a live checkpoint or changing it."""

import argparse
from collections import Counter
import json
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.levels import validation
from sss.suites.ascii_school.residual_report import require
from .audit_t3_lookup import audit as audit_first
from .audit_t3_middle import audit as audit_middle
from .t3_receipt import SEEDS, read


def anchors():
    first, _ = audit_first()
    middle = audit_middle()["middle"]
    return {(run["seed"], run["depth"]["backward"]): run
            for run in first[1::2] + [x["run"] for x in middle]}


def retained(before, middle, after, skills):
    for group in (before, middle, after):
        require(set(group) <= skills.keys() and len(group) == len(set(group)), "Unknown or repeated case")
    a, b, c = map(set, (before, middle, after))
    result = {}
    for label, ids in (("new_kept", (b & c)-a), ("new_lost", b-a-c),
                       ("persistent", a & b & c), ("recovered", (a & c)-b),
                       ("late", c-a-b), ("lost_since_start", a-c)):
        counts = Counter(skills[i] for i in ids)
        result[label] = dict(total=len(ids), skills={k: counts[k] for k in sorted(set(skills.values()))})
    require(sum(result[k]["total"] for k in ("new_kept", "persistent", "recovered", "late")) == len(c),
            "Incomplete endpoint accounting")
    return result


def observe(directory, anchor, end, shared, skills):
    require(16 <= end <= 32, "Invalid observation")
    start = read(directory / "baseline.json")
    require(start["initial"] == anchor["initial"] and start["depth_screen"] == anchor["depth"],
            "Wrong initial state or treatment")
    old = set(start["passed"])
    saved = {}
    fixed = None
    for i in range(1, end+1):
        sub = directory / f"r{i:06d}"
        train = read(sub / "training.json")
        assessment = read(sub / "assessment.json")
        row = assessment["row"]
        hits = set(assessment["passed"])
        fresh = sorted(assessment["fresh"])
        familiar = sorted(assessment["familiar"])
        if i == 1:
            fixed = familiar
        require((train["steps"], train["examples"]) == (64, 2048) and row["round"] == i
                and not row["qualified"] and len(assessment["selection"]) == 2048
                and train["selection"] == digest(assessment["selection"])
                and len(fresh) == len(familiar) == 168 and fixed == familiar, "Bad schedule")
        require(hits <= skills.keys() and len(hits) == len(assessment["passed"])
                and (len(hits), len(old & hits), len(hits-old), len(old-hits)) == tuple(
                    row[k] for k in ("exact", "retained", "gained", "lost")), "Invalid transition")
        require(all(sum(hit for _, hit in assessment[k].values()) == row[k]
                    for k in ("fresh", "familiar")), "Wrong panel score")
        cohort = [train["selection"], fresh, familiar, row["tokens"]]
        signature = digest(cohort)
        require(shared.setdefault(i, signature) == signature, "Different selection, tokens or panels")
        if i <= 16:
            ref = anchor["rounds"][i-1]
            require(ref["paired"] == digest([start["initial"], *cohort])
                    and ref["candidate"] == train["candidate_sha256"]
                    and all(ref[k] == value for k, value in row.items()), "Changed prefix")
        old = hits
        if i in (16, 24, 32):
            saved[i] = assessment["passed"]
    result = dict(round=end, exact=row["exact"], fresh=row["fresh"], familiar=row["familiar"],
                  candidate=train["candidate_sha256"], schedule=digest([shared[i] for i in range(1, end+1)]))
    if end == 32:
        result["retention"] = retained(saved[16], saved[24], saved[32], skills)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("bank", type=Path)
    parser.add_argument("--through", type=int, choices=range(16, 33), required=True)
    parser.add_argument("--first", action="store_true", help="Inspect only the first arm of each staggered pair")
    args = parser.parse_args()
    skills = {key: skill for key, (skill, _) in validation(args.bank).items()}
    prior = anchors()
    shared = {}
    rows = []
    for seed, initial in zip(SEEDS, (2, 3, 2), strict=True):
        for k in ((initial,) if args.first else (2, 3)):
            row = observe(args.root / str(seed) / f"t3k{k}", prior[seed, k], args.through, shared, skills)
            rows.append(dict(row, seed=seed, k=k))
    print(json.dumps(rows, allow_nan=False))


if __name__ == "__main__":
    main()
