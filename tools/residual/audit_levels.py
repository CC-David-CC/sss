"""Check the published snapshots and optionally reconcile the sealed 3072 history."""

import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path

from sss.records import file_sha256
from sss.suites.ascii_school.levels import LEVEL0, catalog, validation
from .audit_dense3072 import END, SEEDS, audit as audit_dense

ROOT = Path(__file__).resolve().parents[2] / "docs"
HISTORY = {
    "rounds.csv": "35bd19c2e346a32caeee3e7a89a18229e676365e4bd67e630aeef7c27f59c8c7",
    "skills.csv": "2764738f3c5ac9ce52e267ccac8fff21c7c481680224fc2a1c1e2d9867030ec0",
    "sources.json": "eb0d352e5c1ab66133e100d2c3f8641b6e1ac4eacc46772eeae84e767400cc53",
}
# For each study, hash summary.json followed by curves.jsonl.
STUDIES = {
    "structured.v1": "ae15b66f28572ba8eb3647d1a7d6deaee3d6d4dca9652a51068947e7fb2a29cf",
    "t3-lookup-v1": "4855b1ade2c8baa44dbfa8a7be39eced28ed7098a56edccfbc33aba9c06e99e8",
    "t3-equal-v1": "0e1911a0d8ef2a55e2dc9290266e1049372e0e23021acd6d434503907afa02b6",
    "dnpa.v1": "20c37646b6a30de37f9b0711111e69eb466ffe3159ecf0008578a53b40dd29ad",
    "dnpa.v2": "0d6dd817b052021ca1e5ef4bb5a10bbc64a66d09933d7afbaf41b7ff515c602d",
    "dnpa.v3": "4139c5a98dbcc2e6bff97cba775d29b1a2e6672f0f6b1897d8ce1ecbc9c17639",
    "dnpa.v4": "cb1451d4774fab74666c3d75a0d706fcac596b064f5fd9b5c8a125dddad73f6b",
    "dnpa.v5": "3d2d4f927df184894e727cc5e0fcfe4820feb15f6ce289700ca042958906d33d",
    "dnpa.v6": "0c3d9600b148cefbdb0881ca9063134c94a78701f9302659b4d934ba7c27f996",
    "dnpa.v7": "7c2bd891562e575e8a6cb26a97fc9f4827cea76f700a50aad2bbef993e8c5282",
    "dnpa.v8": "259e579765cb77d98cec5777a4ad534c6a2249b5acfceb51b66489062f149d95",
    "dnpa.v9": "25c3c9ab79e4b59590f0e3ea8ea22f766a8cff9a48adaf16cd325f5e3f2268f8",
    "dnpa.v10": "120c818250dfcc3de1f06c44b35fc3b3d81ae5a06b3f9d20cd59a4894ce4c68e",
    "dnpa.v11": "f441f931f869804f8dcb83fed5ae0e4ae5bceae7aef0bd7d44eed18c4a38eaa2",
    "dnpa.v12": "e44d008451a069faf94ef77d63ecb6626318bad8541f56f52e54b4cdd7a91ff4",
    "dnpa.v13": "3a51642618a0c4f113eb9dd2719b416c4c07347ea7ddf530051c1d273949cb83",
}


def check_public(root=ROOT):
    info = catalog()
    history = root / "residual/dense3072"
    for name, expected in HISTORY.items():
        if file_sha256(history / name) != expected:
            raise ValueError("Historical scores or sources changed")
    subjects = root / "benchmarks/subjects64.csv"
    if file_sha256(subjects) != "b646f5d94529ee13d56a88cd262812cf01ce66e9470da35376de4b0acc009e1a":
        raise ValueError("Subject scores changed")
    with subjects.open(newline="") as f:
        size = sum(int(x["total"]) for x in csv.DictReader(f))
    branches = {b["id"]: b for b in info["branches"]}
    if set(branches) != {"subjects.v1", *STUDIES} or branches["subjects.v1"]["size"] != size:
        raise ValueError("Branch catalog and reports disagree")
    for name, b in branches.items():
        report = root.parent / b["report"]
        if not report.is_file():
            raise ValueError("Missing branch report")
        if name in STUDIES:
            h = sha256()
            for filename in ("summary.json", "curves.jsonl"):
                h.update((report.parent / filename).read_bytes())
            if h.hexdigest() != STUDIES[name]:
                raise ValueError("Changed experiment records for " + name)
    totals = audit_dense(history)
    return dict(id=LEVEL0, cases=info["baseline"]["cases"], seed_rounds=totals["seed_rounds"],
                skill_rows=totals["skill_rows"], branches=len(branches))


def replay(history, sealed, cases):
    """Read validation pass IDs only from existing receipts. Export aggregate counts."""
    with (history / "rounds.csv").open(newline="") as stream:
        totals = {(int(r["seed"]), int(r["round"])): r for r in csv.DictReader(stream)}
    with (history / "skills.csv").open(newline="") as stream:
        skills = {(int(r["seed"]), int(r["round"]), r["skill"]): int(r["correct"])
                  for r in csv.DictReader(stream)}
    sources = json.loads((history / "sources.json").read_bytes())
    coverage = Counter(skill for skill, _ in cases.values())
    checked = 0
    final = {}
    for src in sources:
        seed = src["seed"]
        folder = sealed / f"dense-{seed}-{END}-v1"
        raw = (folder / "source.sha256").read_bytes()
        if sha256(raw).hexdigest() != src["manifest"]:
            raise ValueError("Wrong sealed manifest")
        hashes = {path: h for h, path in (x.split(maxsplit=1) for x in raw.decode().splitlines())}
        previous = set()
        for step in range(1, END + 1):
            path = f"r{step:06d}/assessment.json"
            payload = (folder / path).read_bytes()
            if sha256(payload).hexdigest() != hashes[path]:
                raise ValueError("Changed assessment")
            receipt = json.loads(payload)
            passed = set(receipt["passed"])
            if len(passed) != len(receipt["passed"]) or not passed <= cases.keys():
                raise ValueError("Invalid pass identities")
            counts = Counter(cases[k][0] for k in passed)
            scores = receipt["scores"]
            if set(scores) != {"ascii." + k for k in coverage}:
                raise ValueError("Changed coverage")
            for name, size in coverage.items():
                score = scores["ascii." + name]
                if (score["total"] != size or score["passed"] != counts[name]
                        or counts[name] != skills[seed, step, name]):
                    raise ValueError("Changed skill outcome")
            expected = dict(round=step, exact=len(passed), retained=len(previous & passed),
                            gained=len(passed - previous), lost=len(previous - passed))
            for key, value in expected.items():
                if receipt["row"][key] != value or int(totals[seed, step][key]) != value:
                    raise ValueError("Changed round or turnover")
            previous = passed
            checked += 1
        final[seed] = len(previous)
    if set(final) != set(SEEDS) or checked != len(totals):
        raise ValueError("Incomplete validation history")
    return dict(assessments=checked, final_correct=final)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bank", type=Path)
    parser.add_argument("--sealed", type=Path)
    args = parser.parse_args()
    if bool(args.bank) != bool(args.sealed):
        parser.error("For private replay supply both --bank and --sealed")
    result = check_public()
    if args.bank:
        result["validation_replay"] = replay(ROOT / "residual/dense3072", args.sealed,
                                             validation(args.bank))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
