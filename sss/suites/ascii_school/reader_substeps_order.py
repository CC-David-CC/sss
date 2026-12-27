"""Practice-order interventions preserving every measured minibatch multiset."""

from .reader_substeps import SEEDS, SIZES, batches

SWITCH = 24576
ENDS = (36864, 49152)
COMMON = 7612
PHASES = (0, 1, 2)


def grid():
    """Original trained parents, then initialization alone under one common order."""
    return tuple((init, init if own else COMMON, phase)
                 for own in (True, False) for phase in PHASES
                 for init in (SEEDS if own else SEEDS[1:]))


def windows(end):
    """Cut where a practice epoch ends or a measurement interrupts one."""
    if end not in ENDS:
        raise ValueError("Unregistered horizon")
    width = SIZES["C"]//8
    start = 0
    while start < end-SWITCH:
        stop = min((start//width+1)*width, (start//3072+1)*3072)
        if (stop-start) % 3:
            raise ValueError("Unbalanced window")
        yield SWITCH+start, SWITCH+stop
        start = stop


def plan(init, stream, phase, end):
    """Return the full prefix. The initialization label never selects a practice example."""
    if type(phase) is not int or (init, stream, phase) not in grid() or end not in ENDS:
        raise ValueError("Unregistered cell")
    order = batches(stream, "staged", end)
    for lo, hi in windows(end):
        k = lo+(hi-lo)//3*phase
        order[lo:hi] = order[k:hi]+order[lo:k]
    return order
