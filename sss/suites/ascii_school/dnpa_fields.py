"""New table families with independent field payloads and reversible demand."""

from random import Random

from sss.records import digest
from .dnpa_generalization import panel_ids
from .dnpa_pairs import Table, contrasts
from .dnpa_readers import reader_panels

ARMS = ("ready", "exact", "uniform", "requested", "shifted", "adaptive")
STEPS = (0, 4, 8, 16, 24, 32, 48)
SEEDS = (6201, 6202, 6203)


def payloads(t, split, i):
    nodes = sorted({s for s, _, _ in t.facts})
    rng = Random(f"fields-v1/{split}/{i}")
    return [dict(zip(nodes, rng.sample(range(256), len(nodes)))) for _ in range(3)]


def record(t, maps, inverse=None):
    def node(x):
        return inverse[x] if inverse else x
    dest = node(t.answer(t.paths[0]))
    values = [[m[node(d)] for m in maps] for _, _, d in t.facts]
    targets = [m[dest] for m in maps]
    if targets != values[t.trace(t.paths[0])[-1]]:
        raise ValueError("Field oracle mismatch")
    return dict(facts=t.facts, start=t.start, path=t.paths[0], values=values, targets=targets)


def fields():
    panels = reader_panels(next_wave=True)
    data, ids = {}, panel_ids(panels)
    for split, tables in panels.items():
        parts = {}
        for i, t in enumerate(tables):
            maps = payloads(t, split, i)
            row = record(Table(t.facts, t.start, t.paths[:1]), maps)
            parts.setdefault("original", []).append(row)
            if split != "practice":
                for k, (item, inverse) in contrasts(t, i).items():
                    edit = record(item, maps, inverse)
                    relevant = k in ("key", "needed", "relation")
                    if any((x != y) != relevant for x, y in zip(row["targets"], edit["targets"], strict=True)):
                        raise ValueError("Invalid field contrast")
                    parts.setdefault(k, []).append(edit)
        ids[split + "_fields"] = digest(parts)
        data[split] = parts
    return data, ids


def plan(seed):
    rng = Random(f"fields-order-v1/{seed}")
    indices = rng.sample(range(1536), 1536)
    out = []
    for i in range(48):
        request = [1 + int((j % 4 == 3) != (i >= 24)) for j in range(32)]
        rng.shuffle(request)
        uniform = [1, 2] * 8
        rng.shuffle(uniform)
        out.append(dict(indices=indices[32*i:32*i+32], request=request, uniform=uniform))
    return out
