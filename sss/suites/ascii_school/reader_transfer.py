"""Explicit side consumption. Disjoint familiar pair and new symbol panels."""

from itertools import permutations, product
from random import Random

from .structured_teaching import ASK, Example

CAUSAL = ("switch", "swap", "needed")
NUISANCE = ("irrelevant", "order", "ids")
VARIANTS = ("original", *CAUSAL, *NUISANCE)
SEEDS = (7411, 7412, 7413)
STEPS = (0, 32, 96, 288, 576, 1152)


def parse(tokens):
    """Decode the wire format independently of the generator and model."""
    if len(tokens) != 11 or tokens[-1] != ASK or tokens[0] not in (0, 1) or tokens[1] != 2:
        raise ValueError("Bad read request")
    a, b = tokens[2:6], tokens[6:10]
    if ({a[0], b[0]} != {0, 1} or a[1] != 2 or b[1] != 2 or {a[2], b[2]} != {3, 4}
            or any(v not in range(8, 26) for v in (a[3], b[3])) or a[3] == b[3]):
        raise ValueError("Bad records")
    return a[3] if a[0] == tokens[0] else b[3]


def build(pair, side, reverse, ids):
    rows = tuple((i, 2, 3+(i ^ ids), v) for i, v in enumerate(pair))
    item = Example((side, 2), rows[::-1] if reverse else rows, pair[side])
    if parse(item.tokens()) != item.value:
        raise ValueError("Wrong answer")
    return item


def group(pair, side, reverse, ids, start, size):
    def replace(which):
        a, b = pair[which], pair[1-which]
        result = list(pair)
        result[which] = start+(2*b-a-start) % size
        return tuple(result)

    cases = (
        (pair, side, reverse, ids), (pair, 1-side, reverse, ids),
        (pair[::-1], side, reverse, ids), (replace(side), side, reverse, ids),
        (replace(1-side), side, reverse, ids), (pair, side, 1-reverse, ids),
        (pair, side, reverse, 1-ids),
    )
    items = {name: build(*args) for name, args in zip(VARIANTS, cases, strict=True)}
    if (len({x.tokens() for x in items.values()}) != len(items)
            or any((x.value != pair[side]) != (k in CAUSAL) for k, x in items.items())):
        raise ValueError("Invalid edit")
    return items


def panel(split, novel=False):
    distance = {"practice": (1, 2, 3), "validation": (4,), "confirmation": (5,)}[split]
    start, size = 8, 12
    if novel:
        if split == "practice":
            raise ValueError("No practice on novel atoms")
        start, size, distance = (20 if split == "validation" else 23), 3, (1,)
    result = []
    for a, b in permutations(range(start, start+size), 2):
        if min(abs(a-b), size-abs(a-b)) not in distance:
            continue
        for args in product((0, 1), repeat=3):
            if split == "practice":
                result.append(build((a, b), *args))
            else:
                result.append(group((a, b), *args, start, size))
    return result


def schedule(seed, steps):
    rng = Random(seed)
    return [i for _ in range((steps+71)//72) for i in rng.sample(range(576), 576)][:8*steps]


def single(item):
    return Example(item.query, (item.rows[item.support()],), item.value)


def controls(groups):
    """Count strict groups for software controls using only parsed rows."""
    def outputs(item):
        tokens = item.tokens()
        requested = parse(tokens)
        left, right = sorted((tokens[2:6], tokens[6:10]))
        return dict(oracle=requested, constant=8, side_only=8+tokens[0], left=left[3],
                    reversed=(left if tokens[0] else right)[3], dynamic_wrong=8+(requested-7) % 18)

    rows = [[outputs(g[k]) for k in VARIANTS] for g in groups]
    counts = {name: sum(all(r[name] == g[k].value for r, k in zip(row, VARIANTS, strict=True))
                        for g, row in zip(groups, rows, strict=True)) for name in rows[0][0]}
    if any(n != (len(groups) if name == "oracle" else 0) for name, n in counts.items()):
        raise ValueError("Invalid software controls")
    return counts
