"""Matched access budgets for early, late, alternating and free practice."""

from collections import defaultdict
from itertools import combinations
from random import Random

from . import dnpa_share as base

PAIRS = tuple(tuple(int(i in pair) for i in range(4)) for pair in combinations(range(4), 2))
SCHEDULES = ("free", "early", "late", "alternating")
CREDITS = ("exact", "ste", "reader", "shift", "mean")
ARMS = ("always", "never", "oracle", "shuffle", "zero", "static",
        *(s+"_"+c for s in SCHEDULES for c in CREDITS))


def generate(splits):
    return base.generate(splits, quota=True)


def order(seed):
    rng = Random(f"quota-order/{seed}")
    cells = defaultdict(list)
    for i in range(1536):
        tag, _, ops = base.design("practice", i//192)[i % 192]
        cells[tag, ops].append(i)
    if len(cells) != 8 or any(len(c) != 192 for c in cells.values()):
        raise ValueError("Unbalanced practice")
    for cell in cells.values():
        rng.shuffle(cell)
    result = []
    for t in range(96):
        batch = [i for cell in cells.values() for i in cell[2*t:2*t+2]]
        rng.shuffle(batch)
        result.extend(batch)
    return result


def override(schedule, step):
    if step >= 16 or schedule == "free":
        return None
    return {"early": step < 8, "late": step >= 8, "alternating": step % 2 == 0}[schedule]


def select(curves):
    for t in base.STEPS[2:-1]:
        a, b = (next(r["groups"] for r in curves[k] if r["step"] == t) for k in ("oracle", "never"))
        if a >= 48 and a-b >= 20:
            return t, True
    return 48, False
