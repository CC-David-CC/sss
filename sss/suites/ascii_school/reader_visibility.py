"""Development contrasts for checking what a second-row scorer can observe."""

from dataclasses import dataclass
from itertools import combinations

from .reader_compose import KEYS, PROGRAMS, Request, functions, solve
from .structured_teaching import PAYLOAD, encode, graph_at

TABLES = 24
START = 816000


def require(condition, name):
    if not condition:
        raise ValueError(name)


def cycle(rows, relation, start):
    links = {s: d for s, r, d, _ in rows if r == 12 + relation}
    require(set(links) == set(links.values()) == set(KEYS), "Incomplete relation")
    path = [start]
    for _ in KEYS[1:]:
        path.append(links[path[-1]])
    require(set(path) == set(KEYS) and links[path[-1]] == start, "Expected one directed cycle")
    return path


def verify(rows, key):
    maps = functions(rows)
    for relation in (0, 1):
        cycle(rows, relation, key)
    return maps


@dataclass(frozen=True)
class Contrast:
    """The first request is unchanged. Later requests vary the first payload."""

    requests: tuple[Request, ...]

    def fixed(self):
        return tuple(r.trace()[1] for r in self.requests)

    def check(self):
        require(self.requests, "Empty contrast")
        first, *rest = self.requests
        require(first.key in KEYS and first.ops in PROGRAMS, "Wrong request")
        position = first.trace()[0]
        candidates = self.fixed()
        require(len(set(candidates)) == len(candidates), "Repeated second target")
        require(len({r.answer() for r in self.requests}) == len(candidates), "Repeated answer")
        for req in self.requests:
            require((req.key, req.ops) == (first.key, first.ops), "Header changed")
            maps = verify(req.table, req.key)
            require(solve(maps, req.key, req.ops) == req.answer(), "Oracle disagreement")
            require(req.trace()[0] == position, "Moved first row")
            require(all(first.table[i] == req.table[i] for i in candidates), "Changed candidate")
        for req in rest:
            changes = []
            for i, (r, t) in enumerate(zip(first.table, req.table, strict=True)):
                require(r[:2] == t[:2], "Moved a row")
                if r != t:
                    changes.append(i)
                    require(r[1] == first.ops[0] + 12, "Changed unrelated operation")
            require(len(changes) == 3 and position in changes, "Expected three changed edges")
            require(sorted(first.table[i][2:] for i in changes) ==
                    sorted(req.table[i][2:] for i in changes), "Reassigned the codebook")
        return self

    def score(self, picks):
        """Score one second-row position per input from any reader, in input order."""
        require(len(picks) == len(self.requests), "Missing prediction")
        require(all(type(i) is int and 0 <= i < 24 for i in picks), "Invalid row")
        hits = sum(a == b for a, b in zip(picks, self.fixed(), strict=True))
        return dict(n=len(picks), correct=hits, complete=hits == len(picks))


def choices(base):
    """Cut the first cycle at the queried source and two later sources."""
    key, ops, rows = base.key, base.ops, base.table
    relation = ops[0]
    path = cycle(rows, relation, key)
    index = {r[0]: i for i, r in enumerate(rows) if r[1] == relation + 12}
    other = {r[0]: r[2] for r in rows if r[1] != relation + 12}
    original = base.trace()[1]
    candidates = {original: [(frozenset(), base)]}
    for p, q in combinations(path[1:], 2):
        edits = {}
        # Rejoin the three arcs in the only other order making one cycle.
        for src, donor in ((key, p), (p, q), (q, key)):
            i, j = index[src], index[donor]
            if other[src] == rows[j][2]:
                break
            edits[i] = rows[i][:2] + rows[j][2:]
        else:
            changed = Request(tuple(edits.get(i, row) for i, row in enumerate(rows)), key, ops)
            target = changed.trace()[1]
            if target not in edits and original not in edits:
                candidates.setdefault(target, []).append((frozenset(edits), changed))
    return candidates


def contrast(rows, key, ops):
    """Largest compatible set under these edits with one request per second target."""
    require(key in KEYS and ops in PROGRAMS, "Expected a two-operation request")
    verify(rows, key)
    base = Request(rows, key, ops)
    options = choices(base)
    original = base.trace()[1]
    others = sorted(set(options) - {original})
    for n in range(len(others), -1, -1):
        for rest in combinations(others, n):
            fixed = {original, *rest}
            group = [base]
            for i in rest:
                selected = next((v for touched, v in options[i] if touched.isdisjoint(fixed)), None)
                if selected is None:
                    break
                group.append(selected)
            else:
                return Contrast(tuple(group)).check()
    raise RuntimeError("Lost original request")


def cases(index):
    require(type(index) is int and 0 <= index < TABLES, "Outside development fixture")
    rows = encode(*graph_at("validation", START + index, 0)).rows
    for ops in PROGRAMS:
        for k in KEYS:
            yield contrast(rows, k, ops)


def supplied(request, shift=0):
    """Compute the next row from the first payload, optionally corrupting the bridge."""
    a, b = request.ops
    i, = [n for n, r in enumerate(request.table) if r[:2] == (request.key, a + 12)]
    key = (request.table[i][3] - PAYLOAD + shift) % len(KEYS)
    j, = [n for n, r in enumerate(request.table) if r[:2] == (key, b + 12)]
    return j
