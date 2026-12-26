"""Frozen regular directed graphs and paired interventions for ASCII lookup."""

from dataclasses import dataclass
from random import Random

from sss.records import digest
from .dnpa_lookup import PREFIX, solve


@dataclass(frozen=True)
class Table:
    facts: tuple[tuple[int, int, int], ...]
    start: int
    paths: tuple[tuple[int, ...], ...]

    def trace(self, path):
        rows = {(s, r): i for i, (s, r, _) in enumerate(self.facts)}
        node, indices = self.start, []
        for relation in path:
            indices.append(rows[node, relation])
            node = self.facts[indices[-1]][2]
        return tuple(indices)

    def answer(self, path):
        header = f"{PREFIX}N{self.start:03d}. Relations: "
        header += " ".join(f"R{r}" for r in path) + "."
        lines = [f"N{s:03d} R{r} N{d:03d}" for s, r, d in self.facts]
        expected = solve("\n".join([header, *lines]), max_hops=5)
        if expected != f"N{self.facts[self.trace(path)[-1]][2]:03d}":
            raise ValueError("Trace and independent oracle disagree")
        return int(expected[1:])

    def topology(self):
        """Canonical under entity renaming and row order, preserving relations."""
        graph = {}
        for s, r, d in self.facts:
            graph.setdefault(s, {})[r] = d
        codes = []
        for root in graph:
            order, ids, code = [root], {root: 0}, []
            for src in order:
                for r in sorted(graph[src]):
                    dest = graph[src][r]
                    if dest not in ids:
                        ids[dest] = len(order)
                        order.append(dest)
                    code.append(ids[dest])
            if len(ids) != len(graph):
                raise ValueError("Disconnected table")
            codes.append(code)
        return digest([len(graph), min(codes)])


def table(split, index, attempt=0):
    if split not in ("practice", "validation", "heldout") or index < 0:
        raise ValueError("Unknown panel")
    rng = Random(f"dnpa-pair-v1/{split}/{index}/{attempt}")
    degree, hops = 2 + index % 2, 1 + index % 3
    nodes = rng.sample(range(256), 24 // degree)
    edges = []
    for r in range(degree):
        while True:
            cycle = rng.sample(nodes, len(nodes))
            links = list(zip(cycle, cycle[1:] + cycle[:1]))
            if all((s, d) not in edges for s, d in links):
                edges.extend(links)
                break
    facts = [(s, i // len(nodes), d) for i, (s, d) in enumerate(edges)]
    rng.shuffle(facts)
    prefix = tuple(rng.randrange(degree) for _ in range(hops - 1))
    paths = tuple(prefix + (r,) for r in rng.sample(range(degree), 2))
    return Table(tuple(facts), rng.choice(nodes), paths)


def contrasts(base, index):
    """First query interventions. Return the inverse ID map for scoring."""
    rng = Random(f"dnpa-intervention-v1/{index}")
    a, b = base.paths
    facts, start = base.facts, base.start
    nodes = sorted({s for s, _, _ in facts})
    rows = base.trace(a)
    target = base.answer(a)
    cases = {}

    def add(name, fs=facts, source=start, path=a, inverse=None):
        changed = Table(tuple(fs), source, (path,))
        result = changed.answer(path)
        if inverse is not None:
            result = inverse[result]
        if (result != target) != (name in ("key", "relation", "needed")):
            raise ValueError("Invalid intervention")
        cases[name] = (changed, inverse)

    add("key", source=rng.choice([n for n in nodes if n != start]))
    add("relation", path=b)
    other = target
    for rel in reversed(b):
        other, = [s for s, r, d in facts if r == rel and d == other]
    add("alternative", source=other, path=b)
    add("order", rng.sample(facts, len(facts)))
    mapping = dict(zip(nodes, rng.sample(range(256), len(nodes))))
    add("ids", [(mapping[s], r, mapping[d]) for s, r, d in facts],
        mapping[start], inverse={v: k for k, v in mapping.items()})

    for name in ("needed", "irrelevant"):
        pairs = [(i, j) for i, (s, r, d) in enumerate(facts)
                 for j, (u, q, v) in enumerate(facts)
                 if r == q and i != j and j not in rows and s != v and u != d
                 and (i == rows[-1] if name == "needed" else i not in rows)
                 and all((x, y) not in ((s, v), (u, d)) for x, _, y in facts)]
        if not pairs:
            raise ValueError("No degree-preserving swap")
        i, j = rng.choice(pairs)
        s, r, d = facts[i]
        u, _, v = facts[j]
        changed = list(facts)
        changed[i], changed[j] = (s, r, v), (u, r, d)
        add(name, changed)
    return cases


def panels(train=1536, validation=192, heldout=192):
    """Reject even renamed graph overlaps, including intervention graphs."""
    seen, result = set(), {}
    for split, count in zip(("practice", "validation", "heldout"), (train, validation, heldout)):
        rows = []
        for i in range(count):
            for attempt in range(100):
                item = table(split, i, attempt)
                keys = {item.topology()}
                if keys & seen:
                    continue
                if split != "practice":
                    try:
                        pairs = contrasts(item, i)
                    except ValueError as exc:
                        if str(exc) == "No degree-preserving swap":
                            continue
                        raise
                    keys.update(pairs[k][0].topology() for k in ("needed", "irrelevant"))
                if not keys & seen:
                    break
            else:
                raise ValueError("Panel collision budget exhausted")
            seen.update(keys)
            if len({item.answer(p) for p in item.paths}) != 2:
                raise ValueError("Queries must distinguish endpoints")
            rows.append(item)
        result[split] = tuple(rows)
    return result
