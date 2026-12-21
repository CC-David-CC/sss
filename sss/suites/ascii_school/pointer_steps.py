"""Opt-in multi-step address task. Hold out whole routing graphs, including both ends."""

import itertools
from functools import lru_cache
from .chat import transcript
from .exercises import one, rand
from .school import School
from sss.records import digest

KEYS = "ABCDEF"
STATES = KEYS + KEYS.lower()
STEPS = 64
BATCH = 48
VERSION = "ascii-steps-v1"


@lru_cache(maxsize=1)
def partitions():
    # Two unordered chains of length three. Every table has two requests at each depth.
    graphs = [p for p in itertools.permutations(KEYS) if p[0] < p[3]]
    rand(VERSION + "/graphs").shuffle(graphs)
    return {"practice": graphs[:288], "fixed": graphs[288:324], "new": graphs[324:]}


def walk(table, start):
    if len(table) != 6 or start not in KEYS or not set(table) <= set(STATES):
        raise ValueError("Malformed lookup")
    steps = []
    for _ in KEYS:
        start = table[KEYS.index(start)]
        steps.append(start)
        if start.islower():
            return "".join(steps)
    raise ValueError("No terminal")


def panel(split, index):
    if type(index) != int or index < 0 or split not in partitions():
        raise ValueError("Unknown panel")
    if split == "fixed" and index:
        raise ValueError("Frozen means one fixed panel")
    r = rand(f"{VERSION}/{split}/{index}")
    graphs = partitions()[split]
    ends = list(itertools.permutations(KEYS.lower(), 2))
    if split == "practice":
        tasks = r.sample(list(itertools.product(graphs, ends)), STEPS * BATCH // 6)
    elif split == "new":
        if index >= len(ends):
            raise ValueError("Unused new tables exhausted")
        tasks = [
            (g, rand(VERSION + "/end/" + "".join(g)).sample(ends, len(ends))[index])
            for g in graphs
        ]
    else:
        tasks = [(p, r.choice(ends)) for p in graphs]
    rows = []
    for graph, terminal in tasks:
        pairs = []
        for chain, end in zip((graph[:3], graph[3:]), terminal, strict=True):
            path = "".join(chain[1:]) + end
            pairs.extend((k, path[i:]) for i, k in enumerate(chain))
        table = "".join(dict(pairs)[key][0] for key in KEYS)
        r.shuffle(pairs)
        for k, path in pairs:
            if walk(table, k) != path:
                raise ValueError("Path oracle disagreement")
            row = one("pointer_steps", f"{KEYS}={table}?{k}", path[-1])
            rows.append((row, path))
    if len({r["id"] for r, _ in rows}) != len(rows):
        raise ValueError("Repeated prompt")
    return rows


def examples(index):
    out = []
    labels = {}
    for row, trace in panel("practice", index):
        lesson = {"skill_id": "ascii.pointer_steps", "row": row}
        uid = digest(lesson)
        out.append(School.example(lesson, uid))
        labels[uid] = trace
    return out, labels


def encoded(split, index):
    if split == "practice":
        raise ValueError("Separate assessments required")
    return [(r["id"], transcript(r), len(path)) for r, path in panel(split, index)]
