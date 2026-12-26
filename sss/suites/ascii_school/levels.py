"""Fixed ASCII School validation and separately reported research branches."""

import argparse
from collections import Counter
from dataclasses import asdict, dataclass
import gzip
import inspect
import json
from pathlib import Path
import re

from sss.records import digest, file_sha256
from . import SKILLS, chat, describe, exercises, oracle, school


LEVEL0 = "ascii-school.level0.v1"
# Commit to the ordered panel and rendered supervision without publishing case IDs.
PANEL = "16e40bc5681f12e195b71585011ef6748d3ddd83ad007e5661d711d979c3830a"
PROTOCOL = "4c9c3c47813ff9fbf40bcf4abd387040f8f530d0686a4400691a53801566677c"


@dataclass(frozen=True)
class Branch:
    id: str
    parent: str
    level: int
    topic: str
    unit: str
    size: int
    report: str


# Parents describe curriculum organization. They imply no qualification.
BRANCHES = (
    Branch("subjects.v1", LEVEL0, 1, "Additional subjects", "validation questions",
           2528, "docs/ASCII-SUBJECTS.md"),
    Branch("t3-lookup-v1", LEVEL0, 1, "Three-pass lookup interventions",
           "held-out tables per tool condition", 18, "docs/residual/t3-lookup-v1/README.md"),
    Branch("t3-equal-v1", LEVEL0, 1, "Paired equality controls", "development families", 12,
           "docs/residual/t3-equal-v1/README.md"),
    Branch("dnpa.v1", LEVEL0, 1, "Shared paths", "held-out graphs", 192,
           "docs/residual/dnpa-v1/README.md"),
    Branch("dnpa.v2", "dnpa.v1", 1, "Fixed routing and credit", "held-out graphs", 192,
           "docs/residual/dnpa-v2/README.md"),
    Branch("dnpa.v3", "dnpa.v1", 1, "Learned paths and unseen depth",
           "graphs per held-out or long panel", 192, "docs/residual/dnpa-v3/README.md"),
    Branch("dnpa.v4", "dnpa.v3", 1, "Multiple readers", "held-out graphs", 192,
           "docs/residual/dnpa-v4/README.md"),
    Branch("dnpa.v5", "dnpa.v4", 2, "Demand reversal", "held-out graphs", 192,
           "docs/residual/dnpa-v5/README.md"),
    Branch("dnpa.v6", "dnpa.v5", 2, "Query and tag binding", "held-out graphs", 192,
           "docs/residual/dnpa-v6/README.md"),
    Branch("dnpa.v7", "dnpa.v6", 2, "Forecasting delayed reader use", "held-out graphs", 192,
           "docs/residual/dnpa-v7/README.md"),
    Branch("dnpa.v8", "dnpa.v7", 2, "Retaining a packet through 64 steps", "held-out graphs", 192,
           "docs/residual/dnpa-v8/README.md"),
    Branch("dnpa.v9", "dnpa.v8", 2, "Overlapping digit requests", "held-out graphs", 192,
           "docs/residual/dnpa-v9/README.md"),
    Branch("dnpa.v10", "dnpa.v9", 2, "Reader interference", "held-out graphs", 192,
           "docs/residual/dnpa-v10/README.md"),
    Branch("dnpa.v11", "dnpa.v10", 2, "Conditional reader sharing", "held-out graphs", 192,
           "docs/residual/dnpa-v11/README.md"),
    Branch("dnpa.v12", "dnpa.v11", 2, "Early reader exposure", "held-out graphs", 192,
           "docs/residual/dnpa-v12/README.md"),
    Branch("dnpa.v13", "dnpa.v12", 2, "Matched reader access", "held-out graphs", 192,
           "docs/residual/dnpa-v13/README.md"),
    Branch("structured.v1", LEVEL0, 1, "Structured selection and location",
           "held-out families per panel", 96, "docs/residual/structured-teaching/replication/README.md"),
)


def catalog():
    """List scopes without pooling scores, promoting models or opening any bank."""
    sources = (school.stream, school.verify, school.node, school.School.cases,
               school.grade, exercises, chat, oracle)
    protocol = digest([describe(), school.CHECKER, *map(inspect.getsource, sources)])
    if protocol != PROTOCOL:
        raise ValueError("Level 0 protocol changed. Use a separate version.")
    sizes = {name: 35 if name == "needle" else 32 for name in SKILLS}
    base = dict(id=LEVEL0, level=0, status="frozen", panel=PANEL, protocol=protocol,
                split="validation", checker="ascii-exact-v2", mode="teacher-forced",
                cases=sum(sizes.values()), by_skill=sizes, report="docs/residual/dense3072/README.md")
    known = {LEVEL0: 0}
    for b in BRANCHES:
        if (not b.id or b.id in known or b.parent not in known or b.level < max(1, known[b.parent])
                or b.size <= 0 or not b.unit):
            raise ValueError("Invalid branch, denominator or parent")
        known[b.id] = b.level
    return dict(baseline=base, branches=[asdict(b) for b in BRANCHES])


def validation(bank):
    """Check only validation. Keep individual case identities local to the caller."""
    base = catalog()["baseline"]
    path = Path(bank) / "validation.jsonl.gz"
    manifest = json.loads((path.parent / "manifest.json").read_bytes())
    if (manifest["name"] != school.NAME or manifest["version"] != school.VERSION
            or manifest["counts"]["validation"] != base["by_skill"]
            or file_sha256(path) != manifest["sha256"]["validation"]):
        raise ValueError("Wrong validation manifest or file")
    panel = []
    cases = {}
    with gzip.open(path, "rb") as stream:
        for line in stream:
            row = json.loads(line)
            case_id, skill = row["id"], row["skill"]
            if case_id in cases or skill not in SKILLS:
                raise ValueError("Duplicate case or unknown skill")
            ids, mask = school.verify(row)
            cases[case_id] = (skill, sum(mask))
            panel.append([skill, case_id, digest(row), digest([list(ids), list(mask)]), sum(mask)])
    if (digest(panel) != PANEL or Counter(s for s, _ in cases.values()) != base["by_skill"]):
        raise ValueError("Different Level 0 examples, order, answers or supervised tokens")
    return cases


def _passed(receipt, cases):
    if (receipt["split"] != "validation"
            or not re.fullmatch("[a-f0-9]{64}", receipt["candidate_sha256"])):
        raise ValueError("Expected a validation receipt and a model identity")
    seen, passed = set(), set()
    for r in receipt["records"]:
        key = r["id"]
        if key not in cases or key in seen:
            raise ValueError("Unknown or duplicate validation result")
        seen.add(key)
        if (type(r["hits"]) is not int or type(r["labels"]) is not int
                or r["labels"] != cases[key][1] or not 0 <= r["hits"] <= r["labels"]
                or r["passed"] is not (r["hits"] == r["labels"])):
            raise ValueError("Inconsistent token evidence")
        if r["passed"]:
            passed.add(key)
    if seen != cases.keys():
        raise ValueError("Incomplete Level 0 receipt")
    return passed


def compare(cases, receipt, previous=None):
    """Reconcile native results.json records. Never include prompts, case IDs or answers."""
    passed = _passed(receipt, cases)
    counts = Counter(cases[k][0] for k in passed)
    report = dict(candidate=receipt["candidate_sha256"], correct=len(passed),
                  cases=len(cases), by_skill={s: counts[s] for s in SKILLS})
    if previous is not None:
        old = _passed(previous, cases)
        report.update(previous=previous["candidate_sha256"], previous_correct=len(old),
                      gained=len(passed - old), lost=len(old - passed), retained=len(old & passed))
    return report


def main(argv):
    parser = argparse.ArgumentParser(prog="sss levels", description=__doc__)
    parser.add_argument("--bank", type=Path, help="Check the original private validation bank")
    parser.add_argument("--receipt", type=Path, help="Reconcile a validation results.json")
    parser.add_argument("--previous", type=Path, help="Compare with another validation results.json")
    args = parser.parse_args(argv)
    if args.receipt and not args.bank:
        parser.error("--receipt requires --bank")
    if args.previous and not args.receipt:
        parser.error("--previous requires --receipt")
    result = catalog()
    if args.bank:
        cases = validation(args.bank)
        result = dict(id=LEVEL0, validation_verified=True, cases=len(cases),
                      labels=sum(n for _, n in cases.values()))
        if args.receipt:
            old = json.loads(args.previous.read_bytes()) if args.previous else None
            result["validation"] = compare(cases, json.loads(args.receipt.read_bytes()), old)
    print(json.dumps(result, indent=2))
    return 0
