"""Prespecified comparisons from a shared checkpoint with identical lesson order."""

from math import cos, pi
from sss.records import digest

TABLES = ("reuse", "independent")
Q4_MODES = ("q4-master", "q4-direct")
UPDATES = Q4_MODES + ("constant", "quarter", "cosine", "batch64", "no-decay")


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
    if mode == "quarter" or mode in Q4_MODES:
        return 0.25
    if mode == "cosine":
        fraction = min((step - 256 * 64) / (32 * 64), 1)
        return 0.25 + 0.375 * (1 + cos(pi * fraction))
    return 1.0
