"""Disjoint decimal payloads with controlled shared and exclusive membership."""

from random import Random

from sss.records import digest
from .dnpa_pairs import contrasts
from .dnpa_readers import reader_panels


ARMS = ("fixed", "oracle", "ste", "soft", "exclusive", "whole", "warm", "expected")
STEPS = (0, 2, 4, 8, 16, 24, 32, 48)
SEEDS = (6201, 6202, 6203)
DIFFERENCES = ((0, 1, 3, 7), (2, 4, 5, 6))


def bits(n):
    return tuple((n >> i) & 1 for i in (2, 1, 0))


def payloads(rng, nodes):
    # Disjoint 2 x 2 blocks of tens and units, both hundreds available.
    tens, ones = [rng.sample(range(10), 10) for _ in range(2)]
    result = {}
    for node, block in zip(nodes, rng.sample(range(25), len(nodes)), strict=True):
        u, v = divmod(block, 5)
        pairs = [(0, 1), tens[2*u:2*u+2], ones[2*v:2*v+2]]
        result[node] = tuple(tuple(rng.sample(p, 2)) for p in pairs)
    return result


def requests(i, transfer):
    first = i//6 % 8
    difference = DIFFERENCES[int(transfer)][i//48 % 4]
    return first, first ^ difference


def resolve(pair, query, tag):
    return tuple(p[x ^ tag] for p, x in zip(pair, bits(query), strict=True))


def generate(splits, *, assignment=None, sharing=False, exposure=False, quota=False):
    data = {}
    panels = reader_panels(compose=True, interference=assignment is not None, sharing=sharing,
                           exposure=exposure, quota=quota)
    for split, tables in panels.items():
        if split not in splits:
            continue
        variants = {}
        for i, table in enumerate(tables):
            rng = Random(f"compose-v1/{split}/{i}")
            nodes = sorted({s for s, _, _ in table.facts})
            digits = payloads(rng, nodes)
            tags = dict(zip(nodes, rng.sample([0, 1]*(len(nodes)//2), len(nodes))))
            dest = table.answer(table.paths[0])
            if assignment is None:
                desired = (i//3) % 2
            else:
                desired, queries = assignment(split, i)
            if tags[dest] != desired:
                other = rng.choice([n for n in nodes if tags[n] == desired])
                tags[dest], tags[other] = tags[other], tags[dest]
            edits = {"original": (table, None)}
            if split != "practice":
                edits.update(contrasts(table, i))
            for name, (item, inverse) in edits.items():
                def node(x):
                    return inverse[x] if inverse else x
                target = node(item.answer(item.paths[0]))
                values = [digits[node(d)] for _, _, d in item.facts]
                flags = [tags[node(d)] for _, _, d in item.facts]
                last = item.trace(item.paths[0])[-1]
                if (values[last], flags[last]) != (digits[target], tags[target]):
                    raise ValueError("Wrong packet address")
                row = dict(facts=item.facts, start=item.start, path=item.paths[0],
                           values=values, tags=flags, pair=digits[target], tag=tags[target])
                if assignment is not None:
                    row["queries"] = queries[:1] if split == "practice" else queries
                for transfer in ((False,) if split == "practice" else (False, True)):
                    for q in (queries[transfer] if assignment is not None else requests(i, transfer)):
                        changed = resolve(digits[target], q, tags[target]) != resolve(digits[dest], q, tags[dest])
                        if changed != (name in ("key", "relation", "needed")):
                            raise ValueError("Incorrect intervention")
                variants.setdefault(name, []).append(row)
        data[split] = variants
    return data, {k: digest(v) for k, v in data.items()}


def order(seed):
    return Random(f"compose-order/{seed}").sample(range(1536), 1536)


def select(curves):
    for t in STEPS[1:-1]:
        a, b = (next(r["groups"] for r in curves[k] if r["step"] == t) for k in ("expected", "fixed"))
        if a >= 48 and a-b >= 20:
            return t, True
    return 16, False
