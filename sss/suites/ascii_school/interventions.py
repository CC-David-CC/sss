"""Prespecified comparisons from a shared checkpoint with identical lesson order."""

from math import cos, pi

from sss.records import digest

NEEDLE = ("needle-control", "needle-query")
TABLES = ("reuse", "independent", *NEEDLE)
TERNARY = ("q2-bf16", "q2-sum4", "q2-sum8")
THREE_BIT = ("q3-sum4", "q3-sum8", "q3-bf16", "q3-fp32")
HIGH_BIT = {f"q{bits}-sum4": bits for bits in (5, 6, 7, 8)}
START_RATES = tuple(sorted({0.00055 * 2**power for power in range(-6, 4)} | {0.0024}))
PACKED_SUMS = {
    **dict.fromkeys(HIGH_BIT, 4),
    "q3-sum4": 4,
    "q3-sum8": 8,
    "q2-sum8": 8,
    "q2-sum4": 4,
    "q4-sum8": 8,
    "q4-sum4": 4,
    "q1-sum4": 4,
}
BINARY = ("q1-bf16", "q1-sum4")
LOW_STATE = {
    **dict.fromkeys(PACKED_SUMS, (False, True)),
    "q3-fp32": (False, True),
    "q3-bf16": (True, True),
    "q2-bf16": (True, True),
    "q1-bf16": (True, True),
    "q4-recompute": (True, True),
    "q4-stream": (True, True),
    "q4-serial": (False, False),
    "q4-grad": (True, False),
    "q4-moments": (False, True),
    "q4-both": (True, True),
}
Q4_MODES = ("q4-master", "q4-direct", *LOW_STATE)
RATES = {"double": 2.0, "half": 0.5, "eighth": 0.125, "sixteenth": 0.0625}
ARITHMETIC = ("fp16-fp32", "fp32-fp32", "fp32-fp64")
ALTERNATING = {
    "step-low-first": (1, 0),
    "step-high-first": (1, 1),
    "round-low-first": (64, 0),
    "round-high-first": (64, 1),
}
PAIRED_BATCH = {
    "big-high": (0.15, 0.1),
    "big-low": (0.1, 0.15),
    "big-fixed": (0.125, 0.125),
}


SMALL_FIRST = {
    name.replace("big-", "small-"): rates for name, rates in PAIRED_BATCH.items()
}
ALL_BATCHES = PAIRED_BATCH | SMALL_FIRST


def batch_order(mode):
    if mode not in ALL_BATCHES:
        raise ValueError("Unknown batch order")
    return (16, 48) if mode in SMALL_FIRST else (48, 16)


def paired_groups(count, nominal, mode="big-fixed"):
    if nominal != 32 or count <= 0 or count % 64:
        raise ValueError("Need complete 64-example pairs")
    a, b = batch_order(mode)
    for start in range(0, count, 64):
        yield start, a
        yield start + a, b


UPDATES = (
    tuple(ALL_BATCHES)
    + tuple(ALTERNATING)
    + ARITHMETIC
    + Q4_MODES
    + tuple(RATES)
    + ("constant", "quarter", "cosine", "batch64", "no-decay")
)


def boundary(mode):
    if mode in NEEDLE:
        return 768
    if mode in TABLES:
        return 64
    if mode in UPDATES:
        return 256
    raise ValueError("Unknown intervention")


def contract(parent, mode):
    if mode in NEEDLE:
        return digest([parent, "needle-practice-v1", mode])
    kind = "table-practice-v1" if boundary(mode) == 64 else "update-study-v1"
    return digest([parent, kind, mode])


def multiplier(mode, step):
    if mode not in UPDATES or step <= 256 * 64:
        raise ValueError("Expected an update after the parent checkpoint")
    if mode in ALL_BATCHES:
        return ALL_BATCHES[mode][(step - 1) % 2]
    if mode in ALTERNATING:
        interval, offset = ALTERNATING[mode]
        phase = ((step - 256 * 64 - 1) // interval + offset) % 2
        return (0.1, 0.15)[phase]
    if mode in RATES:
        return RATES[mode]
    if mode == "quarter" or mode in Q4_MODES or mode in ARITHMETIC:
        return 0.25
    if mode == "cosine":
        fraction = min((step - 256 * 64) / (32 * 64), 1)
        return 0.25 + 0.375 * (1 + cos(pi * fraction))
    return 1.0
