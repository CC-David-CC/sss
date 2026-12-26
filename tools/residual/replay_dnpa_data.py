"""Rebuild the packet pilot inputs and compare them with the 18 published runs."""

import argparse
from dataclasses import astuple
from itertools import product
import json
from pathlib import Path
from random import Random

from sss.records import digest
from sss.suites.ascii_school.dnpa_pairs import panels
from sss.suites.ascii_school.dnpa_report import ARMS, SEEDS

REPORT = Path(__file__).resolve().parents[2] / "docs/residual/dnpa-v1/summary.json"


def practice_order(seed):
    """Independently reconstruct four epochs, each with 48 batches of 32."""
    rng = Random(f"dnpa-schedule-v1/{seed}")
    for _ in range(4):
        epoch = rng.sample(range(1536), 1536)
        for start in range(0, 1536, 32):
            yield epoch[start : start + 32]


def manifest(groups):
    sizes = {"practice": 1536, "validation": 192, "heldout": 192}
    if {k: len(v) for k, v in groups.items()} != sizes:
        raise ValueError("Unexpected panel sizes")
    hashes = {k: digest([astuple(t) for t in v]) for k, v in groups.items()}
    if len(set(hashes.values())) != 3:
        raise ValueError("Repeated split")
    return {
        "tables": sizes,
        "panels": hashes,
        "orders": {str(s): digest(list(practice_order(s))) for s in SEEDS},
    }


def verify(data, settings):
    remaining = set(product(SEEDS, ARMS))
    for run in settings:
        seed = run["seed"]
        key = seed, run["selector"] + "-" + run["arm"]
        if key not in remaining or run["steps"] != 192:
            raise ValueError("Duplicate or unexpected run")
        remaining.remove(key)
        if run["panels"] != data["panels"]:
            raise ValueError("Synthetic panel mismatch")
        if run["order"] != data["orders"][str(seed)]:
            raise ValueError("Training order mismatch")
    if remaining:
        raise ValueError("Incomplete run list")


def export_practice(path, groups):
    """Write only the two-query practice tables in canonical pre-shuffle order."""
    with path.open("x", encoding="ascii", newline="\n") as out:
        for index, t in enumerate(groups["practice"]):
            row = dict(index=index, facts=t.facts, start=t.start, paths=t.paths,
                       targets=[t.answer(p) for p in t.paths])
            out.write(json.dumps(row, separators=(",", ":")) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--practice", type=Path, help="new JSONL file for practice only")
    args = parser.parse_args()
    groups = panels()
    data = manifest(groups)
    settings = json.loads(REPORT.read_text())["settings"]
    verify(data, settings)
    if args.practice is not None:
        export_practice(args.practice, groups)
    print(json.dumps(dict(verified_runs=len(settings), **data), indent=2))


if __name__ == "__main__":
    main()
