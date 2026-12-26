"""Bound first-location changes on BB versus BA using only existing marginal counts."""

import argparse
from pathlib import Path

from sss.suites.ascii_school.reader_address import tables
from sss.suites.ascii_school.reader_ba_long import BLOCKS
from sss.suites.ascii_school.reader_compose import KEYS, OMIT, program_set, views
from .audit_structured_replication import require
from .reader_ba_diagnostic import anchors
from .reader_ba_long import audit_block, load


def aligned(pairs):
    """Match exactly the same first request across second-instruction edits."""
    require(program_set(False) == ((0, 0), (0, 1), (1, 1)) and OMIT == (1, 0), "Different fold")
    seen = set()
    for pair in pairs:
        for key in KEYS:
            ba = views(pair, key, OMIT)
            bb = views(pair, key, (1, 1))
            x, y = ba["original"], bb["original"]
            require(x == bb["second"] and y == ba["second"] and x.inputs()[0] == y.inputs()[0]
                    and x.inputs()[1] != y.inputs()[1] and x.trace()[0] == y.trace()[0]
                    and x.trace()[1] != y.trace()[1] and x.answer() != y.answer(), "Invalid paired edit")
            require(x not in seen, "Duplicate key/table pair")
            seen.add(x)
    require(len(seen) == len(pairs)*len(KEYS) > 0, "Missing pairs")
    return len(seen)


def bounds(n, familiar, ba):
    """Sharp intervals given only the two marginals. The familiar sum includes AA and AB."""
    require(all(type(v) is int for v in (n, familiar, ba))
            and n > 0 and 0 <= familiar <= 3*n and 0 <= ba <= n, "Invalid marginal")
    lo, hi = max(0, familiar-2*n), min(n, familiar)
    return dict(bb=(lo, hi), both=(max(0, lo+ba-n), min(hi, ba)),
                bb_only=(max(0, lo-ba), min(hi, n-ba)),
                ba_only=(max(0, ba-hi), min(ba, n-lo)))


def measure(row, split, n):
    cells = row["scores"][split]["cells"]
    f, b = (cells[key]["stages"] for key in ("familiar", "omitted"))
    require(len(f) == len(b) == 4, "Wrong stage count")
    for layer, (left, right) in enumerate(zip(f, b, strict=True), 1):
        require(left["common"]["families"] == 3*n and right["common"]["families"] == n,
                "Changed denominator")
        edit = right["edits"]["second"]
        require(0 <= edit["both"] <= min(edit["flips"], right["exact"]) <= n
                and edit["flips"] <= n, "Invalid final pair")
        for channel in ("native", "helper"):
            familiar, ba = left[channel][0], right[channel][0]
            yield dict(layer=2*layer, source=channel, familiar=familiar, ba=ba,
                       **bounds(n, familiar, ba), answer_both=edit["both"], answer_flips=edit["flips"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("blocks", type=Path, nargs="*")
    parser.add_argument("--all", action="store_true", help="Include practice, every step and every layer")
    args = parser.parse_args()
    require(len(args.blocks) <= len(BLOCKS), "Unknown horizon")
    runs, _ = anchors()
    for start, path in zip(BLOCKS, args.blocks):
        block = load(path)
        audit_block(runs, block, start)
        runs = block
    sizes = {name: aligned(pairs) for name, pairs in tables().items()}
    print("seed cell update split layer source | familiar BA | BB both BB-only BA-only | answer-both flips")
    for run in runs:
        d = run["design"]
        for row in run["rows"]:
            for split, n in sizes.items():
                for sample in measure(row, split, n):
                    if args.all or (sample["layer"] == 4 and split == "validation" and row is run["rows"][-1]):
                        print(d["seed"], d["cell"], row["step"], split, *sample.values())


if __name__ == "__main__":
    main()
