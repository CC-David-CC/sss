"""Separate familiar instruction contrasts from edits involving BA without a model replay."""

import argparse
from math import isfinite
from pathlib import Path

from sss.suites.ascii_school.reader_address import tables
from sss.suites.ascii_school.reader_ba_long import BLOCKS
from sss.suites.ascii_school.reader_compose import KEYS, OMIT, PROGRAMS, views
from .audit_structured_replication import require
from .reader_ba_diagnostic import anchors
from .reader_ba_long import audit_block, load

EDITS = ("first", "second", "alternative")


def aligned(pairs):
    """Check each contrast is an involution on this exact set of scored requests."""
    require(OMIT == (1, 0), "Different omitted program")
    n = len(pairs)*len(KEYS)
    for pair in pairs:
        lookup = {(op, k): views(pair, k, op) for op in PROGRAMS for k in KEYS}
        for (op, k), group in lookup.items():
            original = group["original"]
            for name in EDITS:
                edit = group[name]
                position = int(name == "second")
                expected = tuple(bit ^ (i == position) for i, bit in enumerate(op))
                require(edit.ops == expected and (edit.key == k) == (name != "alternative")
                        and lookup[edit.ops, edit.key]["original"] == edit
                        and lookup[edit.ops, edit.key][name] == original
                        and (original.answer() == edit.answer()) == (name == "alternative"),
                        "Non-reversible instruction edit")
    return n


def separate(familiar, omitted, n, name):
    """BA contributes one direction per pair. Its reverse occurs exactly once in familiar."""
    require(name in EDITS and familiar["common"]["families"] == 3*n
            and omitted["common"]["families"] == n and n > 0, "Unknown contrast")
    f, b = familiar["edits"][name], omitted["edits"][name]
    within, crossing = {}, {}
    for key in ("both", "flips"):
        value = f[key]-b[key]
        require(type(value) is int and value % 2 == 0, "Unpaired edit count")
        within[key], crossing[key] = value//2, b[key]
    for row in (within, crossing):
        capacity = n-row["flips"] if name == "alternative" else row["flips"]
        require(0 <= row["flips"] <= n and 0 <= row["both"] <= capacity, "Invalid instruction pair")
    require(2*within["both"]+crossing["both"] <= familiar["exact"]
            and crossing["both"] <= omitted["exact"], "Too few original hits")
    if "state" in f:
        # Reversing a request negates and interchanges before/after, preserving their difference.
        metrics = ["state", "logits"]
        if name != "alternative":
            metrics.append("shift")
        for key in metrics:
            a, z = (e["before"]-e["after"] if key == "shift" else e[key] for e in (f, b))
            within[key], crossing[key] = (3*a-z)/2, z
            require(isfinite(within[key]) and isfinite(z), "Nonfinite mean")
    return within, crossing


def measurements(row, sizes):
    for split, n in sizes.items():
        cells = row["scores"][split]["cells"]
        a, b = (cells[k] for k in ("familiar", "omitted"))
        for control, left in a["controls"].items():
            for name in EDITS:
                for p in separate(left, b["controls"][control], n, name):
                    if control == "solver":
                        require(p["both"] == n, "Solver failed")
                    if control in ("constant", "blind"):
                        require(p["flips"] == 0 and p["both"] == (n//12 if name == "alternative"
                                and left["exact"] else 0), "Constant response failed")
        for i, (x, y) in enumerate(zip(a["stages"], b["stages"], strict=True), 1):
            for name in EDITS:
                yield split, 2*i, name, *separate(x, y, n, name)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("blocks", type=Path, nargs="*")
    p.add_argument("--all", action="store_true")
    args = p.parse_args()
    require(len(args.blocks) <= len(BLOCKS), "Unknown horizon")
    runs, _ = anchors()
    for start, path in zip(BLOCKS, args.blocks):
        block = load(path)
        audit_block(runs, block, start)
        runs = block
    sizes = {s: aligned(pairs) for s, pairs in tables().items()}
    print("seed cell step split layer edit | familiar both flips state logits shift | same for BA")
    for run in runs:
        d = run["design"]
        for row in run["rows"]:
            for split, layer, edit, f, b in measurements(row, sizes):
                if args.all or (layer == 8 and row is run["rows"][-1]):
                    print(d["seed"], d["cell"], row["step"], split, layer, edit, "|", *f.values(), "|", *b.values())


if __name__ == "__main__":
    main()
