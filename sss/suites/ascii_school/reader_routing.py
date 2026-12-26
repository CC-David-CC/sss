"""Controlled composition of two command bits with a previously explicit reader."""

from itertools import product
from random import Random

from .reader_transfer import build, parse

COMMANDS = tuple(product((0, 1), repeat=2))
CHANGE = ("first", "second", "swap", "rotate")
PRESERVE = ("both", "order", "ids")
EDITS = ("original", *CHANGE, *PRESERVE)
ROUTERS = ("oracle", "synthesis", "reverse", "left", "right", "random", "learned")


def synthesize(examples):
    candidates = [t for t in product((0, 1), repeat=4)
                  if all(t[COMMANDS.index(cmd)] == target for cmd, target in examples)]
    if len(candidates) != 1:
        raise ValueError("Need a unique truth table")
    return candidates[0]


def practice():
    return [(bits, int(bits[0] != bits[1])) for bits in COMMANDS]


def cases():
    rows = []
    for i, (a, b), order, ids in product(range(12), COMMANDS, (0, 1), (0, 1)):
        pair = (8+i, 8+(i+6) % 12)
        rotated = tuple(8+(v-7) % 12 for v in pair)
        variants = ((a, b, pair, order, ids), (1-a, b, pair, order, ids),
                    (a, 1-b, pair, order, ids), (a, b, pair[::-1], order, ids),
                    (a, b, rotated, order, ids), (1-a, 1-b, pair, order, ids),
                    (a, b, pair, 1-order, ids), (a, b, pair, order, 1-ids))
        group = {}
        for name, (x, y, values, rev, tags) in zip(EDITS, variants, strict=True):
            item = build(values, (x+y) % 2, rev, tags)
            if parse(item.tokens()) != values[int(x != y)]:
                raise ValueError("Bad composition")
            group[name] = ((x, y), item)
        base = group["original"][1]
        if any((item.value != base.value) != (name in CHANGE) for name, (_, item) in group.items()):
            raise ValueError("Bad substitution edit")
        rows.append(group)
    return rows


def route(groups, learned):
    if len(learned) != 4 or not set(learned) <= {0, 1} or len(groups) % 2:
        raise ValueError("Malformed routing panel")
    rng = Random(7411)
    permutations = {k: rng.sample([0, 1]*(len(groups)//2), len(groups)) for k in EDITS}
    table = synthesize(practice())
    paths = {name: [] for name in ROUTERS}
    for i, group in enumerate(groups):
        for key in EDITS:
            cmd, _ = group[key]
            oracle = int(cmd[0] != cmd[1])
            j = COMMANDS.index(cmd)
            outputs = (oracle, table[j], 1-oracle, 0, 1, permutations[key][i], learned[j])
            for name, side in zip(ROUTERS, outputs, strict=True):
                paths[name].append(side)
    return paths
