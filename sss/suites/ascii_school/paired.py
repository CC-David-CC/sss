"""Audit schedule changes from matched SSS receipts without exposing lessons."""

import argparse
import json
from pathlib import Path

from .curves import points


def compare(reference, control):
    if reference["initial"] != control["initial"]:
        raise ValueError("Initialization mismatch")
    for doc in (reference, control):
        list(points(doc))
    results = []
    for seed, (a, b) in enumerate(
        zip(reference["observations"], control["observations"], strict=True), 4201
    ):
        first = None
        for i, (x, y) in enumerate(zip(a, b, strict=True), 1):
            if x["fresh_panel"] != y["fresh_panel"]:
                raise ValueError("Fresh probes differ")
            if first is None:
                if x["selection"] != y["selection"]:
                    first = i
                elif any(
                    x[k] != y[k]
                    for k in ("candidate", "skills", "fresh_skills", "tokens")
                ):
                    raise ValueError("Mismatch before intervention")
            results.append(
                dict(
                    seed=seed,
                    round=i,
                    first_changed=first,
                    reference=x["exact"],
                    balanced=y["exact"],
                    reference_fresh=x["fresh"],
                    balanced_fresh=y["fresh"],
                    reference_tokens=x["tokens"],
                    balanced_tokens=y["tokens"],
                )
            )
    return results


if __name__ == "__main__":
    import csv
    import sys

    parser = argparse.ArgumentParser()
    parser.add_argument("reference", type=Path)
    parser.add_argument("control", type=Path)
    args = parser.parse_args()
    rows = compare(
        *(json.loads(p.read_bytes()) for p in (args.reference, args.control))
    )
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
