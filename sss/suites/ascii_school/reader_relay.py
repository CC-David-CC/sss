"""Fresh development graphs for swapping independently learned lookup modules."""

from dataclasses import replace
from hashlib import sha256
from random import Random

from .reader_address import tables as address, topology
from .reader_chain import DEPTHS, KEYS, VIEWS, calls, solve, suite
from .reader_compose import tables as screen
from .structured_schedule import WIDTH, unpack
from .structured_teaching import PAYLOAD, encode, graph_at

PRACTICE = "6ef2c455201889f6df60d616f7674b8461b8f2a16242cf3e839b362bf25010e6"
EDITS = (*VIEWS, "payload")
READERS = ("repeat", "new", "packet_baseline", "packet_route", "sequence_baseline", "sequence_route")


def fresh():
    seen = {topology(rows) for data in (screen(), address()) for pairs in data.values() for rows, _ in pairs}
    groups = []
    for i in range(220008, 220056):
        for attempt in range(100):
            graph, payload = graph_at("validation", i, attempt)
            if graph.topology() not in seen:
                break
        else:
            raise ValueError("Graph exhaustion")
        e = encode(graph, payload)
        rows = tuple(Random(f"relay-1/{i}").sample(e.rows, 24))
        if topology(rows) != graph.topology():
            raise ValueError("Changed topology")
        seen.add(graph.topology())
        groups.append(dict(original=e, order=replace(e, rows=rows)))
    return groups


def disjoint(groups, stream):
    if sha256(stream).hexdigest() != PRACTICE or len(stream) != WIDTH*98304:
        raise ValueError("Wrong practice stream")
    held = {topology(g["original"].rows) for g in groups}
    if len(held) != 48:
        raise ValueError("Repeated validation graph")
    for i in range(0, len(stream), WIDTH):
        if topology(unpack(stream[i:i+WIDTH]).rows) in held:
            raise ValueError("Practice overlap")


def recode(example):
    def shift(n):
        return PAYLOAD+(n-PAYLOAD+1) % len(KEYS)

    return replace(example, rows=tuple((s, r, d, shift(v)) for s, r, d, v in example.rows),
                   value=shift(example.value))


def items(groups):
    original = calls(groups)
    other = calls([{k: recode(v) for k, v in g.items()} for g in groups])
    return original | {(g, order+2, r, k): e for (g, order, r, k), e in other.items()}


def programs(bank, depth):
    """Only the first invocation reads the edited payload table."""
    if depth not in DEPTHS:
        raise ValueError("Unknown depth")
    counts = []
    for group in suite(bank, depth):
        start, ops, original = group["original"]
        g, _, rel = ops[0]
        changed = [(g, 2, rel), *ops[1:]]
        truth = solve(bank, start, changed)
        k = start
        for op, expected in zip(changed, truth, strict=True):
            k = bank[*op, k].value-PAYLOAD
            if k != expected:
                raise ValueError("Wrong recoding")
        if any(a == b for a, b in zip(truth, original, strict=True)):
            raise ValueError("Failed permutation contrast")
        counts.append(truth[-1])
        if len(counts) == len(KEYS):
            if sorted(counts) != list(KEYS):
                raise ValueError("Unbalanced recoding")
            counts.clear()
        yield group | {"payload": (start, changed, truth)}
