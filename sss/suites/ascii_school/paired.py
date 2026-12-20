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
        budgets = [r["tokens"] for r in b]
        if budgets != sorted(set(budgets)):
            raise ValueError("Non-increasing token count")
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
            within = next((r for r in reversed(b) if r["tokens"] <= x["tokens"]), None)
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
                    under_budget_round=within["round"] if within else None,
                    under_budget_tokens=within["tokens"] if within else None,
                    under_budget_exact=within["exact"] if within else None,
                )
            )
    return results


def skill_changes(reference, control, window=8):
    """Summarize matched trailing rounds. Repeated cases are correlated."""
    compare(reference, control)
    if not 1 <= window <= len(reference["observations"][0]):
        raise ValueError("Invalid trailing window")
    result = []
    for seed, (a, b) in enumerate(
        zip(reference["observations"], control["observations"], strict=True), 4201
    ):
        for k in sorted(a[-1]["fresh_skills"]):
            row = dict(seed=seed, skill=k, first=len(a) - window + 1, last=len(a))
            for name, group in (("original", a), ("balanced", b)):
                row[name] = sum(r["skills"]["ascii." + k] for r in group[-window:])
                row[name + "_fresh"] = sum(
                    r["fresh_skills"][k] for r in group[-window:]
                )
            result.append(row)
    return result


if __name__ == "__main__":
    import csv
    import sys

    parser = argparse.ArgumentParser()
    parser.add_argument("reference", type=Path)
    parser.add_argument("control", type=Path)
    parser.add_argument("--skills", type=int, metavar="TRAILING_ROUNDS")
    args = parser.parse_args()
    docs = [json.loads(p.read_bytes()) for p in (args.reference, args.control)]
    rows = compare(*docs) if args.skills is None else skill_changes(*docs, args.skills)
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
