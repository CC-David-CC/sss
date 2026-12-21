"""Plan shard placements across distinct filesystems for two full generations."""

import csv
import sys
from itertools import product
from pathlib import Path

GIB = 1 << 30
FIELDS = ("net0_bytes", "net1_bytes", "moment_bytes")


def placements(row, free, *, flexible=False):
    if len(free) != 3 or any(type(x) != int or x < 0 for x in free):
        raise ValueError("Need free bytes on fast, scratch and root")
    sizes = [int(row[k]) for k in FIELDS]
    if min(sizes) <= 0 or sum(sizes) != int(row["checkpoint_tensor_bytes"]):
        raise ValueError("Invalid payload")
    for order in product(range(3), repeat=6):
        if not flexible and order[:3] != order[3:]:
            continue
        if order[2] != 0 or order[5] != 0:
            continue
        remaining = list(free)
        for device, n in zip(order, sizes * 2, strict=True):
            remaining[device] -= n + 64 * 1024**2
        if min(remaining) >= 6 * GIB:
            yield order, remaining


def plan(row, free, *, flexible=False):
    choices = list(placements(row, free, flexible=flexible))
    if not choices:
        return "no allocation"
    order, remaining = max(choices, key=lambda p: (min(p[1]), p[1][2]))
    return (
        "".join("FSR"[i] for i in order)
        + " "
        + str(round((min(remaining) - 6 * GIB) / GIB, 3))
        + " GiB margin"
    )


if __name__ == "__main__":
    with (
        Path(__file__).resolve().parents[2] / "docs/residual/moe-budget.csv"
    ).open() as f:
        for r in csv.DictReader(f):
            free = list(map(int, sys.argv[1:]))
            print(r["profile"], plan(r, free), plan(r, free, flexible=True))
