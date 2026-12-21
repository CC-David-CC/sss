"""Reconcile the four completed scratch cells and emit one private seed receipt."""

import argparse
import json
from pathlib import Path

from sss.suites.ascii_school.rate_depth import RATES, SEEDS, match

from .depth_receipt import report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--seed", type=int, required=True, choices=SEEDS)
    args = parser.parse_args()
    rows = []
    for label, rate in RATES.items():
        rows.extend(
            report(
                args.root, args.seed, 3, prefix=label, arms=((2, 1), (2, 2)), peak=rate
            )
        )
    print(match(rows, args.seed))
    with args.output.open("x") as f:
        f.write(json.dumps(rows, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
