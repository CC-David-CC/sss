"""Build a new report from independently replayed, signed-off checkpoint groups."""

import argparse, json
from pathlib import Path
from sss.suites.ascii_school.pointer_report import collect
from sss.suites.ascii_school.residual_report import read


def main():
    p = argparse.ArgumentParser()
    p.add_argument("output", type=Path)
    p.add_argument("replays", nargs="+", type=Path)
    a = p.parse_args()
    data = collect([read(t) for t in a.replays])
    with a.output.open("x") as f:
        json.dump(data, f, indent=1, allow_nan=False)
        f.write("\n")


if __name__ == "__main__":
    main()
