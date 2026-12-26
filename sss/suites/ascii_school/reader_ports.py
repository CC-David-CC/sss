"""Counterbalance content exposure separately from the operation on pairs."""

from itertools import product
from random import Random

from .reader_transfer import CAUSAL, VARIANTS, panel
from .structured_teaching import ASK, Example

SEEDS = (7511, 7512, 7513)
STEPS = (0, 96, 384, 768, 1152, 1728, 2304)
CURRICULA = ("grounded", "control")


def alphabet(seed):
    if seed not in (7510, *SEEDS):
        raise ValueError("Unknown seed")
    return Random(f"ports-v2/{seed}").sample(range(8, 26), 18)


def parse(tokens):
    """Parse either record width without consulting the generator or target."""
    if len(tokens) not in (7, 11) or tokens[0] not in (0, 1) or tokens[1] != 2 or tokens[-1] != ASK:
        raise ValueError("Invalid request")
    facts = {}
    used, values = set(), set()
    for i in range(2, len(tokens)-1, 4):
        side, op, name, value = tokens[i:i+4]
        if (side not in (0, 1) or op != 2 or name not in (3, 4) or value not in range(5, 26)
                or side in facts or name in used or value in values):
            raise ValueError("Invalid fact")
        facts[side] = value
        used.add(name)
        values.add(value)
    if tokens[0] not in facts:
        raise ValueError("Missing side")
    return facts[tokens[0]]


def remap(item, symbols):
    rows = tuple((*r[:3], symbols[r[3]-8]) for r in item.rows)
    result = Example(item.query, rows, symbols[item.value-8])
    if parse(result.tokens()) != result.value:
        raise ValueError("Incorrect target")
    return result


def practice(seed, curriculum):
    if curriculum not in CURRICULA:
        raise ValueError("Unknown curriculum")
    symbols = alphabet(seed)
    pairs = [remap(e, symbols) for e in panel("practice")]
    copies = []
    for j in range(48):
        index = 12+j % 6 if curriculum == "grounded" and j >= 24 else j % 12
        value = symbols[index]
        for side, name in product((0, 1), (3, 4)):
            item = Example((side, 2), ((side, 2, name, value),), value)
            if parse(item.tokens()) != value:
                raise ValueError("Incorrect copy")
            copies.append(item)
    return pairs, copies


def schedule(seed, epochs=24):
    rng = Random(seed)
    result = []
    for _ in range(epochs):
        pairs, copies = rng.sample(range(576), 576), rng.sample(range(192), 192)
        for i in range(24):
            result.extend((0, pairs[j:j+8]) for j in range(24*i, 24*i+24, 8))
            result.append((1, copies[8*i:8*i+8]))
    return result


def panels(seed, split):
    if split not in ("validation", "confirmation") or split == "confirmation" and seed == 7510:
        raise ValueError("Invalid assessment")
    symbols = alphabet(seed)
    def transform(groups, mapping):
        return [{k: remap(g[k], mapping) for k in VARIANTS} for g in groups]
    extra = panel(split, True)
    result = dict(base=transform(panel(split), symbols), extra=transform(extra, symbols))
    if split == "confirmation":
        result["unsupported"] = transform(extra, symbols[:15]+[5, 6, 7])
    return result


def controls(groups):
    def outputs(e):
        t = e.tokens()
        wanted = parse(t)
        left, right = sorted((t[2:6], t[6:10]))
        return dict(oracle=wanted, constant=8, side_only=8+t[0], left=left[3],
                    reversed=(left if t[0] else right)[3], dynamic_wrong=5+(wanted-4) % 21)
    counts = {}
    for group in groups:
        replies = {k: outputs(group[k]) for k in VARIANTS}
        if any((group[k].value != group["original"].value) != (k in CAUSAL) for k in VARIANTS):
            raise ValueError("Changed edit semantics")
        for method in replies["original"]:
            hit = all(replies[k][method] == group[k].value for k in VARIANTS)
            counts[method] = counts.get(method, 0)+int(hit)
    if not counts or any(n != (len(groups) if k == "oracle" else 0) for k, n in counts.items()):
        raise ValueError("Invalid control")
    return counts
