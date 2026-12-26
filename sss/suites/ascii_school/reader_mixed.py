"""Pair symbols of different practice roles without changing any training panel."""

from itertools import product

from .reader_ports import alphabet, controls, parse
from .reader_transfer import CAUSAL, VARIANTS, build


def groups(seed):
    base = alphabet(seed)[:12]
    extra = alphabet(seed)[12:15]

    def change(x):
        return base[(base.index(x)+3) % 12] if x in base else extra[(extra.index(x)+1) % 3]

    result = []
    for i, value in enumerate(base):
        for orientation, side, order, ids in product((0, 1), repeat=4):
            pair = value, extra[i % 3]
            if orientation:
                pair = pair[::-1]

            def edit(index):
                return tuple(change(v) if index == j else v for j, v in enumerate(pair))

            items = (build(pair, side, order, ids), build(pair, 1-side, order, ids),
                     build(pair[::-1], side, order, ids), build(edit(side), side, order, ids),
                     build(edit(1-side), side, order, ids), build(pair, side, 1-order, ids),
                     build(pair, side, order, 1-ids))
            result.append(dict(zip(VARIANTS, items, strict=True)))
    return result


def audit(data, seed):
    base, extra = set(alphabet(seed)[:12]), set(alphabet(seed)[12:15])
    if len(data) != 192 or len({g["original"].tokens() for g in data}) != 192:
        raise ValueError("Wrong mixed census")
    for g in data:
        if tuple(g) != VARIANTS or len({e.tokens() for e in g.values()}) != len(VARIANTS):
            raise ValueError("Bad edit")
        for k, e in g.items():
            values = {row[-1] for row in e.rows}
            if (len(values & base) != 1 or len(values & extra) != 1 or e.value != parse(e.tokens())
                    or (e.value != g["original"].value) != (k in CAUSAL)):
                raise ValueError("Bad mixed target")
    counts = controls(data)
    for name, subset in (("always_base", base), ("always_extra", extra)):
        counts[name] = sum(all(e.value in subset for e in g.values()) for g in data)
        if counts[name]:
            raise ValueError("Demand shortcut")
    return counts
