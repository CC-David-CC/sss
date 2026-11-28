"""Compare Boolean case exports from two attempts at the same coding fixture."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sss.studies.paired_rates import paired_rates


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    args = parser.parse_args()
    try:
        before = json.loads(args.before.read_text())
        after = json.loads(args.after.read_text())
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
