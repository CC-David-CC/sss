"""Compare training windows and split every failed reorder pair by its original response."""

import argparse
import sys
from math import fsum

from sss.suites.ascii_school.reader_substeps_row_order import ARMS, ENDS, SEEDS, STEP
from .reader_ba_diagnostic import locations
from .reader_substeps import require
from .reader_substeps_direct_fit import windows_of
from .reader_substeps_lag_loss import csv_bytes
from .reader_substeps_row_report import analyze, blocks

PARTS = ("wrong_first_miss", "wrong_second_miss", "wrong_both_found", "wrong_reorder_only", "passed")
SIZES = {"practice": (2304, 768), "validation": (1728, 576), "fresh": (1728, 576)}


def errors(cell, n):
    """The row rankings and the first three errors refer to the original, never the edit."""
    rank = locations(cell, "native")
    final = cell["stages"][-1]
    correct = final["exact"]
    passed = final["edits"]["order"]["both"]
    paths = cell["dependency"]["native"]
    require(type(n) is int and n > 0 and final["common"]["families"] == n == cell["membership"]["n"],
            "Wrong panel size")
    require(all(type(x) is int for x in (correct, passed)) and 0 <= passed <= correct <= n,
            "Invalid reorder total")
    counts = [paths[k]["n"]-paths[k]["exact"] for k in ("first_miss", "second_miss", "both")]
    counts.extend((correct-passed, passed))
    require(sum(counts) == n and all(type(x) is int and x >= 0 for x in counts), "Incomplete partition")
    return dict(total=n, first=rank["first"], second=rank["second"], both=rank["both"],
                joint=rank["exact_both"], exact=correct, **dict(zip(PARTS, counts, strict=True)))


def training(block):
    """Read all four 3,072-update periods. Keep gradients separate from objective terms."""
    means = windows_of(block, 3072)
    require(len(means) == 4, "Four periods required")
    for i, values in enumerate(means, 1):
        answer, helper, norm, first, second = (values[k] for k in (0, 1, 2, 8, 9))
        require(min(answer, helper, norm, first, second) >= 0, "Negative training measure")
        yield dict(end=block["design"]["start"]+i*3072, answer=answer, helper=helper,
                   first_cost=first, second_cost=second, grad_norm=norm,
                   objective=fsum((answer, helper*.25, first*.125, second*.125)))


def tables(grid):
    # Retain the original pairing, predecessor, control and identity checks.
    analyze(grid, ENDS[-1])
    periods, results = [], []
    for seed in SEEDS:
        for arm in ARMS:
            for step in ENDS:
                item = grid[seed, arm, step]
                key = dict(seed=seed, arm=arm, step=step)
                for period in training(item):
                    periods.append(dict(**key, **period))
                require(periods[-1]["end"] == step and step-STEP == item["design"]["start"],
                        "Unexpected update boundary")
                scores = item["rows"][-1]["scores"]
                for panel, sizes in SIZES.items():
                    for name, size in zip(("familiar", "omitted"), sizes, strict=True):
                        cell = scores[panel]["native"]["cells"][name]
                        results.append(dict(**key, panel=panel, orders=name, **errors(cell, size)))
    return dict(periods=periods, results=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", choices=("periods", "results"))
    args = parser.parse_args()
    sys.stdout.buffer.write(csv_bytes(tables(blocks(ENDS[-1]))[args.table]))


if __name__ == "__main__":
    main()
