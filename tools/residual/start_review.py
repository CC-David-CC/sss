"""Accept only complete matched CPU development screens."""

import csv
import math
import sys
from itertools import product

MODES = ("random", "orthogonal", "sample", "pca", "white")
SEEDS = (4201, 4202, 4203)


def review(rows):
    seen = {}
    for r in rows:
        key = int(r["seed"]), r["mode"], int(r["step"])
        values = tuple(
            float(r[k])
            for k in ("init_s", "train_s", "train_nll", "grad_norm", "held_nll")
        )
        if key in seen or not all(math.isfinite(v) and v >= 0 for v in values):
            raise ValueError("Duplicate or invalid observation")
        seen[key] = values
    if set(seen) != set(product(SEEDS, MODES, range(1, 9))):
        raise ValueError("Incomplete design")
    out = []
    for seed, mode in product(SEEDS, MODES):
        prev = 0
        for i in range(1, 9):
            init, t, _, _, nll = seen[seed, mode, i]
            if t <= prev or init != seen[seed, mode, 1][0]:
                raise ValueError("Inconsistent timing")
            prev = t
        out.append((seed, mode, nll, nll - seen[seed, "random", 8][-1], init, t))
    return out


if __name__ == "__main__":
    result = review(csv.DictReader(sys.stdin))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["seed", "mode", "held_nll", "delta_nll", "init_s", "train_s"])
    writer.writerows(result)
