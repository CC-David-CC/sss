"""One-hop structured teaching on fresh regular graphs. No model dependency."""

from dataclasses import dataclass
from random import Random

from .dnpa_generalization import family
from .dnpa_pairs import Table, contrasts, table

VALUES = 12
PAYLOAD = 14
ASK, STOP, MASK = 26, 27, 28
RELEVANT = ("key", "relation", "needed")
NUISANCE = ("order", "ids", "irrelevant", "alternative")


@dataclass(frozen=True)
class Example:
    query: tuple[int, int]
    rows: tuple[tuple[int, int, int, int], ...]
    value: int

    def support(self):
        matches = [i for i, row in enumerate(self.rows) if row[:2] == self.query]
        if len(matches) != 1 or self.rows[matches[0]][3] != self.value:
            raise ValueError("Invalid query or payload")
        return matches[0]

    def tokens(self):
        # The suffix consists of an answer prompt, never a teacher token.
        return (*self.query, *(v for row in self.rows for v in row), ASK)


def encode(graph, payload):
    relation, = graph.paths[0]
    dest = graph.answer((relation,))  # independent text executor and trace
    rows = tuple((s, 12+r, d, PAYLOAD+payload[d]) for s, r, d in graph.facts)
    item = Example((graph.start, 12+relation), rows, PAYLOAD+payload[dest])
    item.support()
    return item


def graph_at(split, index, attempt):
    raw = table(split, 300000+6*index, attempt)
    rng = Random(f"teaching-1/{split}/{index}/{attempt}")
    ids = dict(zip(sorted({s for s, _, _ in raw.facts}), rng.sample(range(12), 12)))
    edges = [(ids[s], r, ids[d]) for s, r, d in raw.facts]
    targets = list(range(12))*2
    positions = list(range(24))
    relations = [0, 1]*12
    block = Random(f"placement-1/{split}/{index//24}")
    for field in (targets, positions, relations):
        block.shuffle(field)
    j = index % 24
    q = ids[raw.start], relations[j]
    pos = next(i for i, row in enumerate(edges) if row[:2] == q)
    edges[pos], edges[positions[j]] = edges[positions[j]], edges[pos]
    graph = Table(tuple(edges), q[0], ((q[1],), (1-q[1],)))
    dest = graph.answer(graph.paths[0])
    codes = rng.sample(range(12), 12)
    other = codes.index(targets[j])
    codes[dest], codes[other] = codes[other], codes[dest]
    return graph, tuple(codes)


def variants(graph, codes, index):
    original = encode(graph, codes)
    rows = {"original": original}
    for name, (g, inverse) in contrasts(graph, index).items():
        values = codes
        if inverse is not None:
            # Compress the renamed IDs back into the same input alphabet.
            ids = {node: i for i, node in enumerate(sorted(inverse))}
            values = tuple(codes[inverse[node]] for node in sorted(inverse))
            g = Table(tuple((ids[s], r, ids[d]) for s, r, d in g.facts), ids[g.start], g.paths)
        item = encode(g, values)
        if ((item.value != original.value) != (name in RELEVANT)
                or item.tokens() == original.tokens() or len(item.tokens()) != len(original.tokens())):
            raise ValueError("Invalid intervention")
        rows[name] = item
    return rows


def panels(practice=768, validation=48, heldout=0, *, extra=0):
    seen, data = set(), {}
    # Reserve the original validation families before extending practice.
    for name, n in (("practice", practice), ("validation", validation), ("extra", extra), ("heldout", heldout)):
        if n < 0 or n % 24:
            raise ValueError("Use complete placement blocks")
        if n == 0:
            continue
        groups = []
        split = "practice" if name == "extra" else name
        start = practice if name == "extra" else 0
        for i in range(start, start+n):
            for attempt in range(100):
                graph, codes = graph_at(split, i, attempt)
                try:
                    keys = family(graph, i, split != "practice")
                except ValueError as exc:
                    if str(exc) == "No degree-preserving swap":
                        continue
                    raise
                if keys.isdisjoint(seen):
                    break
            else:
                raise ValueError("Family exhaustion")
            seen.update(keys)
            groups.append(variants(graph, codes, i) if split != "practice"
                          else {"original": encode(graph, codes)})
        data.setdefault(split, []).extend(groups)
    return data


def copy_group(item):
    # The positive control has one visible record and its own two interventions.
    row = item.rows[item.support()]
    src, rel, dest, value = row
    other = PAYLOAD+(value-PAYLOAD+1) % VALUES
    return {"original": Example(item.query, (row,), value),
            "needed": Example(item.query, ((src, rel, dest, other),), other),
            "ids": Example(((src+1) % VALUES, rel),
                           (((src+1) % VALUES, rel, (dest+1) % VALUES, value),), value)}
