"""Prespecified comparisons from a shared checkpoint with identical lesson order."""

from math import cos, pi
from sss.records import digest

TABLES = ("reuse", "independent")
TERNARY = ("q2-bf16", "q2-sum4", "q2-sum8")
THREE_BIT = ("q3-sum4", "q3-sum8", "q3-bf16", "q3-fp32")
PACKED_SUMS = {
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
UPDATES = (
    ARITHMETIC
    + Q4_MODES
    + tuple(RATES)
    + ("constant", "quarter", "cosine", "batch64", "no-decay")
)


def boundary(mode):
    if mode in TABLES:
        return 64
    if mode in UPDATES:
        return 256
    raise ValueError("Unknown intervention")


def contract(parent, mode):
    kind = "table-practice-v1" if boundary(mode) == 64 else "update-study-v1"
    return digest([parent, kind, mode])


def multiplier(mode, step):
    if mode not in UPDATES or step <= 256 * 64:
        raise ValueError("Expected an update after the parent checkpoint")
    if mode in RATES:
        return RATES[mode]
    if mode == "quarter" or mode in Q4_MODES or mode in ARITHMETIC:
        return 0.25
    if mode == "cosine":
        fraction = min((step - 256 * 64) / (32 * 64), 1)
        return 0.25 + 0.375 * (1 + cos(pi * fraction))
    return 1.0
