"""Frozen two-operation prompt interventions. No model or GPU dependency."""

from itertools import product

from .reader_compose import KEYS, PROGRAMS, Request
from .reader_substeps_row_order import ARMS, SEEDS, check

PLAN = "d98fb0861ffd9a3c659eeccd96e9fec4029aa2f87e0947f54b64074225814743"
STEPS = (196608, 245760)
FIRST = ("self", "repeat", "shift", "row", "wrong")
SECOND = ("free", "correct", "swapped")
CONDITIONS = tuple(product(FIRST, SECOND))
NAMES = tuple("".join("AB"[v] for v in ops) for ops in PROGRAMS)


def schedule():
    return tuple(product(STEPS, SEEDS, ARMS))


def donors(pairs):
    """Return indices into the standard two-order census. Use input tokens only."""
    calls = [Request(table, key, ops) for pair in pairs for table in pair
             for ops in PROGRAMS for key in KEYS]
    which = {call: i for i, call in enumerate(calls)}
    check(len(which) == len(calls) > 0 and len(calls) == len(pairs)*96, "Repeated or missing census row")
    indices = []
    for call in calls:
        ops = (call.ops[0],)*2
        indices.append((which[Request(call.table, call.key, ops)],
                        which[Request(call.table, (call.key+1) % len(KEYS), ops)]))
    return calls, indices


def contrasts():
    """Each pair is ordered control first and intervention second."""
    for second in SECOND:
        for a, b in (("self", "repeat"), ("shift", "repeat"), ("self", "row"), ("wrong", "row")):
            yield (a, second), (b, second)
    for first in FIRST:
        for a in ("free", "swapped"):
            yield (first, a), (first, "correct")


def rescue(readings):
    """Require a strict improvement in stopped originals and reorder pairs over both controls."""
    check(len(readings) == 3 and set(readings) == {"target", "baseline", "negative"}, "Missing arm")
    measures = [(r["exact"], r["edits"]["order"]["both"]) for r in readings.values()]
    check(all(type(a) is type(b) is int and 0 <= b <= a <= 576 for a, b in measures), "Invalid count")
    candidate = readings["target"]
    return all(candidate["exact"] > readings[k]["exact"]
               and candidate["edits"]["order"]["both"] > readings[k]["edits"]["order"]["both"]
               for k in ("baseline", "negative"))
