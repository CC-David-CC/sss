"""Matched composition streams after short and long isolated field practice."""

from .reader_substeps import SEEDS, batches
from .reader_substeps_long import field_plan

FORKS = (24576, 49152)
END = 73728
STRIDE = 3072


def waves():
    """Return (field endpoint, total start) for each three-seed wave."""
    result = []
    for offset in range(0, END-FORKS[0], STRIDE):
        forks = FORKS if offset//STRIDE % 2 == 0 else FORKS[::-1]
        result.extend((fork, fork+offset) for fork in forks if fork+offset < END)
    return tuple(result)


def plan(seed, fork):
    if seed not in SEEDS or fork not in FORKS:
        raise ValueError("Unknown field fork")
    prefix = field_plan(seed)[:fork]
    composition = batches(seed, "direct", 49152)
    return prefix + composition[:END-fork]


def readings(fork, match):
    if fork not in FORKS or match not in ("composition", "total"):
        raise ValueError("Unknown contrast")
    start = fork if match == "composition" else FORKS[-1]
    return start+12288, start+24576
