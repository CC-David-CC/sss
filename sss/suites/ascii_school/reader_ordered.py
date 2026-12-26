"""Omitted program and run order for the matched two-operation credit study."""

from random import Random

from .reader_address import SEEDS
from .reader_compose import PROGRAMS

FOLDS = {"BA": (1, 0), "AB": (0, 1), "AA": (0, 0), "BB": (1, 1)}
SIGNALS = ("answer", "trace", "both", "shift", "first", "second", "reversed", "native")
CELLS = tuple(arch+"_"+s for s in SIGNALS for arch in ("packet", "sequence"))


def rotation(seed):
    # Keep both halves intact so all three seeds reach the matched interim block.
    k = 2*SEEDS.index(seed)
    return CELLS[k:8]+CELLS[:k]+CELLS[8+k:]+CELLS[8:8+k]


def order(seed):
    if seed not in SEEDS or set(FOLDS.values()) != set(PROGRAMS):
        raise ValueError("Wrong seed or folds")
    rng = Random(seed)
    return [i for _ in range(8) for i in rng.sample(range(2304), 2304)]
