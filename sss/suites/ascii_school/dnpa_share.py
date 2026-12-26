"""Paired evidence where the dependency on a sibling request switches."""

from functools import lru_cache
from random import Random

from sss.records import digest
from . import dnpa_compose as base

ARMS = ("always", "never", "oracle", "shuffle", "ste", "exact", "zero", "reader", "shift")
MODES = {"none": (0, 0), "both": (1, 1), "first": (1, 0), "second": (0, 1)}
STEPS = (0, 8, 16, 24, 32, 48, 64, 96)
SEEDS = base.SEEDS


@lru_cache(maxsize=32)
def design(split, block):
    # For each hop use all 8 x 8 request pairs. Balance the tag within
    # each low-bit pair, then balance operation pairs within those cells.
    rng = Random(f"share-1/{split}/{block}")
    rows = []
    for hop in range(3):
        cells = []
        for x in range(2):
            for y in range(2):
                patterns = [(t, op) for t in range(2) for op in MODES.values() for _ in range(2)]
                rng.shuffle(patterns)
                for i, (tag, op) in enumerate(patterns):
                    cells.append((tag, (2*(i//4)+x, 2*(i%4)+y), op))
        rng.shuffle(cells)
        rows.append(cells)
    return tuple(v for triple in zip(*rows, strict=True) for v in triple)


def assign(split, i):
    tag, pair, _ = design(split, i//192)[i % 192]
    return tag, (pair, pair)


def masks(pair, tag, operations):
    result = []
    for j, op in enumerate(operations):
        who = j ^ (op ^ tag)
        result.append(((pair[j] & 6) | (pair[who] & 1)) ^ (7*tag))
    return tuple(result)


def generate(splits, *, exposure=False, quota=False):
    data, _ = base.generate(splits, assignment=assign, sharing=True, exposure=exposure, quota=quota)
    for split, variants in data.items():
        for i, row in enumerate(variants["original"]):
            _, _, op = design(split, i//192)[i % 192]
            row["operation"] = op
    return data, {k: digest(v) for k, v in data.items()}


def order(seed):
    return Random(f"share-order/{seed}").sample(range(1536), 1536)


def select(curves):
    for t in STEPS[1:-1]:
        a, b = (next(r["groups"] for r in curves[k] if r["step"] == t) for k in ("oracle", "never"))
        if a >= 48 and a-b >= 20:
            return t, True
    return 48, False
