"""Matched composition streams after short and long isolated field practice."""

from .reader_substeps import SEEDS, batches
from .reader_substeps_long import ANCHORS, field_plan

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


# Verified original checkpoints, separate from the recomputed-layer stack.
PINS = {
    24576: {
        7612: "1509ef643802c4d7d4c4130a48de8f8164b3b0689519545e27a3ea749617132e",
        7613: "6a3c6303fd0b5d521dea482358bffe3c6f467f9eb4076d7b4f3a88183bf970c4",
        7614: "7f251323b13b7c9bd1fa990137433e1535c5e8db5421ecf0f6ccf856efa34cb5",
    },
    49152: {
        7612: "fd117da9060a39c3c05b42c254e7210db135c827ad1c7fdc19207b7d22def7f5",
        7613: "9f0b27b9a432848a260e806116b1781dd678bc464775a7ae49d0680c510c4ec8",
        7614: "31d286fcca479e412b1b71853c95e19e6a0ce98a1e779cfef4ebdac6565076e8",
    },
}


def check_parent(parent, fork, start, seed, *, mini=False):
    """Match the fork even when both branches have the same cumulative clock."""
    cfg = parent["design"]
    small = mini and start in (7, 9)
    if fork not in FORKS or seed not in SEEDS or not (small if mini else (fork, start) in waves()):
        raise ValueError("Unregistered switch")
    initial = start == (7 if mini else fork)
    if (cfg["seed"] != seed or cfg["mini"] != mini or parent["rows"][-1]["step"] != start
            or cfg["schedule"] != ("p4_fields" if initial else "p4_compose")
            or not mini and cfg["anchor"] != ANCHORS[seed]):
        raise ValueError("Wrong field history")
    if initial:
        if not mini and parent["sha256"] != PINS[fork][seed]:
            raise ValueError("Different field checkpoint")
    elif (cfg["fork"] != fork or cfg["start"] != start-(2 if mini else STRIDE)
          or not mini and cfg["field_parent"] != PINS[fork][seed]):
        raise ValueError("Crossed field branches")
