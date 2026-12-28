"""Sharp bounds on new successes that persist across the last two readings."""

import argparse
import csv
from itertools import product
from pathlib import Path
import sys


def bounds(total, base, transitions):
    """Count initially wrong groups correct at both final saves, from aggregate counts.

    Each pair contains the number correct now and the number correct both now
    and one save ago. Use one unchanged cohort and the same binary outcome.
    """
    if type(total) is not int or type(base) is not int or not 0 <= base <= total or total == 0:
        raise ValueError("Expected the population and initial number correct")
    pairs = list(transitions)
    if len(pairs) < 2:
        raise ValueError("Need two readings after the starting point")
    failed = total - base
    old = base
    low = high = 0
    for j, (now, kept) in enumerate(pairs):
        if (type(now) is not int or type(kept) is not int or not 0 <= now <= total
                or not max(0, old + now - total) <= kept <= min(old, now)):
            raise ValueError("Impossible adjacent counts")
        lost = old - kept
        if j == len(pairs) - 1:
            return max(0, low - lost), min(high, kept)

        # Let x be the initially wrong groups among the old successes. The
        # others, failed-x, are among the old failures. The two pools can be
        # sampled independently to keep old successes and add new ones.
        gained = now - kept
        stayed_wrong = total - old - gained
        possible_low, possible_high = total, 0
        for x in range(low, high + 1):
            a = max(0, x - lost) + max(0, failed - x - stayed_wrong)
            b = min(x, kept) + min(failed - x, gained)
            possible_low = min(possible_low, a)
            possible_high = max(possible_high, b)
        # Changing x by one moves each endpoint by at most one, so the union
        # of these integer intervals has no gaps.
        low, high, old = possible_low, possible_high, now


SEEDS = (7612, 7613, 7614)
STEPS = (159744, 172032, 184320, 196608)
ARMS = ("original", "fixed", "varying")
SIZES = {"practice": 768, "validation": 576, "fresh": 576}
ORDERS = ("familiar", "omitted")
HEADER = ("seed", "panel", "orders", "arm", "step", "total", "fork_strict",
          "retained", "added_min", "added_max")


def integer(text):
    if not isinstance(text, str) or not text.isascii() or not text.isdecimal():
        raise ValueError("Expected a nonnegative decimal count")
    return int(text)


def summarize(records):
    """Read the complete 172032 or 196608 public row-order table. No raw logs needed."""
    grid = {}
    for row in records:
        key = (integer(row["seed"]), row["panel"], row["orders"], row["arm"], integer(row["step"]))
        if key in grid:
            raise ValueError("Repeated reading")
        grid[key] = tuple(integer(row[k]) for k in ("total", "strict", "retained", "lost", "gained"))

    steps = STEPS[:2] if len(grid) == 108 else STEPS
    if set(grid) != set(product(SEEDS, SIZES, ORDERS, ARMS, steps)):
        raise ValueError("Expected a complete matched cohort")

    out, parents = [], {}
    for seed, panel, orders, arm in product(SEEDS, SIZES, ORDERS, ARMS):
        key = seed, panel, orders
        size = SIZES[panel] * (3 if orders == "familiar" else 1)
        history = []
        for step in steps:
            n, now, kept, lost, gained = grid[key + (arm, step)]
            if not history:
                start = parents.setdefault(key, kept + lost)
                previous = start
            if n != size or now != kept + gained or previous != kept + lost:
                raise ValueError("Broken population, parent or transition")
            history.append((now, kept))
            previous = now
        low, high = bounds(size, start, history)
        out.append((*key, arm, steps[-1], size, start, kept, low, high))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("readings", type=Path, help="Row-order readings.csv")
    args = parser.parse_args()
    with args.readings.open(encoding="utf-8", newline="") as stream:
        source = csv.DictReader(stream)
        if not source.fieldnames or len(set(source.fieldnames)) != len(source.fieldnames):
            raise ValueError("Invalid CSV header")
        rows = summarize(source)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(HEADER)
    writer.writerows(rows)


if __name__ == "__main__":
    main()
