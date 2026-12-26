"""Separate the necessity of a request from correlations with its sibling."""

from functools import lru_cache
from random import Random

from . import dnpa_compose as base

ARMS = ("fixed", "oracle", "ste", "soft", "masked_ste", "masked_soft", "shift_ste", "shift_soft")


@lru_cache(maxsize=32)
def block(split, index, hop):
    rng = Random(f"interference-v1/{split}/{index}/{hop}")
    cells = [[], []]
    for first in range(8):
        for tag in range(2):
            for slot in range(4):
                cells[(first.bit_count() ^ tag ^ slot) & 1].append((tag, first, slot))
    for cell in cells:
        rng.shuffle(cell)
    return tuple(x for pair in zip(*cells, strict=True) for x in pair)


def assignment(split, i):
    tag, q, slot = block(split, i//192, i % 3)[(i//3) % 64]
    return tag, tuple((q, q ^ support[slot]) for support in base.DIFFERENCES)


def generate(splits):
    return base.generate(splits, assignment=assignment)


def select(curves):
    t, passed = base.select({"expected": curves["soft"], "fixed": curves["fixed"]})
    return (t, True) if passed else (24, False)
