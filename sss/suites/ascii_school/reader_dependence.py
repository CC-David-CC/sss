"""Matched command evidence and role masks. Core has no tensor dependency."""

from itertools import product

from .reader_commands import EXAMPLES, MODES, PRACTICE, answer, pack

TASKS = ("own", "other", "either", "different")
JOINT = ((1, 1), (1, 1))
OWN = ((1, 0), (0, 1))
OTHER = OWN[::-1]
CLOSED = ((0, 0), (0, 0))


def enabled(task, c):
    x, y = c
    return {"own": c, "other": (y, x), "either": (x | y,)*2, "different": (x ^ y,)*2}[task]


def targets(task, cases, shift=False):
    return tuple(answer(enabled(task, c), (x+shift) % 12, (y+shift) % 12) for c, x, y in cases)


def evidence(rows):
    assigned = dict(zip(PRACTICE, rows, strict=True))
    if any(pair not in MODES for pair in assigned.values()):
        raise ValueError("Bad practice relation")
    counts = tuple(tuple(sum(assigned[(0, 0), x, y][j] != assigned[command, x, y][j]
                             for x, y in product(range(12), repeat=2))
                         for command in OWN) for j in range(2))
    mask = tuple(tuple(int(n > 0) for n in row) for row in counts)
    return counts, mask


def masks(task):
    counts, keep = evidence(targets(task, PRACTICE))
    swap = tuple(row[::-1] for row in keep)
    return counts, dict(joint=JOINT, own=OWN, other=OTHER, discovered=keep, swapped=swap,
                        blind=JOINT, shift=JOINT)


def edits(task, predictions):
    truth = pack(targets(task, EXAMPLES))
    decisions = pack(predictions)
    result = {}
    for role, bit in product(range(2), repeat=2):
        scores = {k: dict(n=0, both=0, flips=0, wrong_change=0) for k in ("relevant", "nuisance")}
        for a in EXAMPLES:
            c, x, y = a
            if c[bit]:
                continue
            b = (tuple(v | int(i == bit) for i, v in enumerate(c)), x, y)
            need = truth[a][role] != truth[b][role]
            flip = decisions[a][role] != decisions[b][role]
            r = scores["relevant" if need else "nuisance"]
            r["n"] += 1
            r["both"] += decisions[a][role] == truth[a][role] and decisions[b][role] == truth[b][role]
            r["flips"] += flip
            r["wrong_change"] += need != flip
        result[f"{role}/{bit}"] = scores
    return result
