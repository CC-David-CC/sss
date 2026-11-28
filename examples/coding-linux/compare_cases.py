"""Compare Boolean case exports from two attempts at the same coding fixture."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sss.studies.paired_rates import paired_rates


def recovery_cases(receipt):
    if not isinstance(receipt, dict) or not isinstance(receipt.get("cases"), list):
        raise ValueError("Expected recovery receipt with a cases list")
    outcomes = {}
    expected = {}
    for row in receipt["cases"]:
        if not isinstance(row, dict):
            raise ValueError("Expected a graded recovery case")
        key = row.get("id")
        if not isinstance(key, str) or not key or key in outcomes:
            raise ValueError("Expected distinct nonempty recovery case IDs")
        if row.get("outcome") not in ("correct", "incorrect") or "expected" not in row:
            raise ValueError("Both receipts must contain graded cases with expected answers")
        outcomes[key] = row["outcome"] == "correct"
        expected[key] = json.dumps(row["expected"], sort_keys=True)
    return outcomes, expected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--recovery-receipts", action="store_true",
                        help="compare graded case rows from two Linux recovery receipts")
    args = parser.parse_args()
    try:
        before = json.loads(args.before.read_text())
        after = json.loads(args.after.read_text())
        if args.recovery_receipts:
            before, before_expected = recovery_cases(before)
            after, after_expected = recovery_cases(after)
            if before_expected != after_expected:
                raise ValueError("Recovery cases have different expected answers")
        rates = paired_rates(before, after)
    except (ValueError, OSError) as error:
        parser.error(str(error))

    groups = {(False, True): [], (True, False): [], (True, True): [], (False, False): []}
    for case in sorted(before):
        groups[before[case], after[case]].append(case)
    result = dict(cases=rates["baseline"]["total"], before_passed=sum(before.values()),
                  after_passed=sum(after.values()), gained=groups[False, True],
                  regressed=groups[True, False], retained=groups[True, True],
                  still_incorrect=groups[False, False])
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
