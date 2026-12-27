"""Continue all twelve practice rotations alongside the three historical controls."""

from .reader_substeps import SIZES
from .reader_substeps_extension import EXTENSIONS, continued
from .reader_substeps_order import ENDS, SWITCH, grid, plan as prefix

BASE = ENDS[-1]
STEP = 12288


def blocks():
    return tuple((*cell, end) for end in EXTENSIONS for cell in grid()
                 if cell[0] != cell[1] or cell[2] != 0)


def parent(init, stream, phase, end):
    """Return the preceding block of this same trajectory. Never fork at a new phase."""
    block = init, stream, phase, end
    if any(type(v) is not int for v in block) or block not in blocks():
        raise ValueError("Unregistered training block")
    return init, stream, phase, end-STEP


def windows(end):
    """The first new batch is partway through an epoch that started before BASE."""
    if type(end) is not int or end not in EXTENSIONS:
        raise ValueError("Unregistered extension")
    width = SIZES["C"]//8
    start = BASE
    while start < end:
        left = width-(start-SWITCH) % width
        stop = min(start+left, (start//3072+1)*3072, end)
        if (stop-start) % 3:
            raise ValueError("Unbalanced window")
        yield start, stop
        start = stop


def plan(init, stream, phase, end):
    """Replay any of the fifteen full orders, including the historical phase-zero cells."""
    if (any(type(v) is not int for v in (init, stream, phase, end))
            or (init, stream, phase) not in grid() or end not in EXTENSIONS):
        raise ValueError("Unregistered history")
    order = continued(stream, end)
    order[:BASE] = prefix(init, stream, phase, BASE)
    for lo, hi in windows(end):
        k = lo+phase*((hi-lo)//3)
        order[lo:hi] = order[k:hi]+order[lo:k]
    return order
