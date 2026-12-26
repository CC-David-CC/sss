"""Two internal reads on the same table. Practice and validation only."""

from dataclasses import dataclass
from itertools import product
from random import Random

from .structured_teaching import ASK, PAYLOAD, VALUES, panels

KEYS = tuple(range(VALUES))
SINGLE = ((0,), (1,))
PROGRAMS = tuple(product((0, 1), repeat=2))
OMIT = (1, 0)
STEPS = (0, 96, 288, 576)


@dataclass(frozen=True)
class Request:
    table: tuple[tuple[int, int, int, int], ...]
    key: int
    ops: tuple[int, ...]

    def trace(self):
        if self.key not in KEYS or self.ops not in SINGLE+PROGRAMS:
            raise ValueError("Invalid instruction")
        path, key = [], self.key
        for op in self.ops:
            i, = [i for i, row in enumerate(self.table) if row[:2] == (key, op+12)]
            path.append(i)
            key = self.table[i][3]-PAYLOAD
            if key not in KEYS:
                raise ValueError("Invalid bridge symbol")
        return tuple(path)

    def inputs(self):
        second = 12+self.ops[1] if len(self.ops) == 2 else None
        return (self.key, 12+self.ops[0], *(v for row in self.table for v in row), ASK), second

    def answer(self):
        return self.table[self.trace()[-1]][3]


def functions(rows):
    codes = {d: v-PAYLOAD for _, _, d, v in rows}
    if len(rows) != 24 or sorted(codes) != list(KEYS) or sorted(codes.values()) != list(KEYS):
        raise ValueError("Invalid content")
    edges = {(s, r-12): d for s, r, d, _ in rows}
    if set(edges) != set(product(KEYS, range(2))):
        raise ValueError("Incomplete dependency table")
    maps = tuple(tuple(codes[edges[k, r]] for k in KEYS) for r in range(2))
    if any(sorted(f) != list(KEYS) for f in maps) or any(maps[0][k] == maps[1][k] for k in KEYS):
        raise ValueError("Invalid relations")
    return maps


def solve(maps, k, ops):
    for op in ops:
        k = maps[op][k]
    return k+PAYLOAD


def tables():
    data = panels()
    out = {}
    for name, n in (("practice", 64), ("validation", 48)):
        pairs = []
        for i, g in enumerate(data[name][:n]):
            rows = g["original"].rows
            if name == "practice":
                other = tuple(Random(f"compose-1/{i}").sample(rows, len(rows)))
            else:
                other = g["order"].rows
            if rows == other or sorted(rows) != sorted(other) or functions(rows) != functions(other):
                raise ValueError("Wrong reordering")
            pairs.append((rows, other))
        out[name] = tuple(pairs)
    return out


def program_set(single, omitted=OMIT):
    if omitted not in PROGRAMS:
        raise ValueError("Unknown fold")
    return SINGLE if single else tuple(op for op in PROGRAMS if op != omitted)


def training(data, single=False, omitted=OMIT):
    return [Request(rows, k, ops) for rows, _ in data["practice"]
            for ops in program_set(single, omitted) for k in KEYS]


def schedule(single=False, seed=7610):
    rng = Random(seed)
    count = 64*len(program_set(single))*VALUES
    return [i for _ in range(STEPS[-1]*8//count) for i in rng.sample(range(count), count)]


def views(pair, key, ops):
    rows, other = pair
    maps = functions(rows)
    first = (1-ops[0], *ops[1:])
    alternative = maps[first[0]].index(maps[ops[0]][key])
    group = dict(original=Request(rows, key, ops), key=Request(rows, (key+1) % VALUES, ops),
                 first=Request(rows, key, first), order=Request(other, key, ops),
                 alternative=Request(rows, alternative, first))
    if len(ops) == 2:
        group["second"] = Request(rows, key, (ops[0], 1-ops[1]))
    target = solve(maps, key, ops)
    for name, req in group.items():
        y = req.answer()
        if (y != solve(maps, req.key, req.ops)
                or (y == target) != (name in ("original", "order", "alternative"))):
            raise ValueError("Broken contrast")
    return group


def shortcuts(req):
    maps = functions(req.table)
    code = req.ops
    return dict(solver=solve(maps, req.key, code), constant=PAYLOAD, identity=req.key+PAYLOAD,
                first=solve(maps, req.key, code[:1]), last=solve(maps, req.key, code[-1:]),
                reversed=solve(maps, req.key, code[::-1]), fixed=solve(maps, req.key, (0, 1)[:len(code)]))
