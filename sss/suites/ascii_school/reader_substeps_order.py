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


# Only these original field models can supply the same-parent comparisons.
# The common-order 7613/7614 prefixes must be trained separately.
FIELD_PINS = {
    7612: "40dcfcca0467eea7f54ee8a435382f6d84ceb92eede5a513809e761031627267",
    7613: "e63bf9e80ea464fef65f34544a562667db8e02cf43064195aed9534fb00b279e",
    7614: "06d74692a7c5f6dd2e286f583101b2e87fde97b71decb01aee03ef4b79047ac7",
}
INITIAL = {
    7612: "73cd3eb2a2e3391ca380bfa7479a3e3ce8abafa71be7020044b5c966ef04c152",
    7613: "fb9a40eb9d2a3823a6b28a8cc75c60fc896d2659824b064d1bb17cdaf423867e",
    7614: "cfc2984f66d2893e6d25a0ab3fc7b5feab11eb77a9240bb280a788dae44a5644",
}


def blocks():
    """Four shared prefix blocks, then twelve histories at each composition boundary."""
    prefixes = [(init, COMMON, 0, end) for end in (12288, SWITCH) for init in SEEDS[1:]]
    continuations = [(*cell, end) for end in ENDS for cell in grid() if cell[0] != cell[1] or cell[2]]
    return tuple(prefixes+continuations)


def parent(init, stream, phase, end):
    """Return a pinned original, earlier block identity or None for a fresh common prefix."""
    if any(type(x) is not int for x in (init, stream, phase, end)) or (init, stream, phase, end) not in blocks():
        raise ValueError("Not a registered training block")
    if end == 12288:
        return None
    if end == ENDS[0] and init == stream:
        return FIELD_PINS[init]
    return init, stream, (phase if end == ENDS[1] else 0), end-12288


def block_plan(init, stream, phase, end):
    """Full update order through an allowed training endpoint, including its prefix."""
    parent(init, stream, phase, end)
    if end <= SWITCH:
        return batches(stream, "staged", end)
    return plan(init, stream, phase, end)
