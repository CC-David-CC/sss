"""Matched allocation sets and development split for selective packet rewriting."""

from collections import Counter
from hashlib import sha256
from random import Random

from .reader_address import topology
from .reader_compensation import excluded, panel as compensation
from .reader_crossing import family
from .reader_fanout_fresh import panel as fanout
from .reader_relay import PRACTICE, WIDTH, fresh as relay, unpack
from .structured_teaching import graph_at, variants

SPLITS = {"practice": (256008, 48), "validation": (258000, 96)}


def candidates(prior):
    seen = excluded() | prior
    for items in (compensation(), relay(), fanout()):
        seen.update(topology(x.rows) for g in items for x in g.values())
    result = {}
    for split, (start, size) in SPLITS.items():
        groups = []
        for i in range(start, start+size):
            for attempt in range(100):
                graph, code = graph_at(split, i, attempt)
                try:
                    g = variants(graph, code, i)
                except ValueError as e:
                    if str(e) != "No degree-preserving swap":
                        raise
                    continue
                keys = {topology(x.rows) for x in g.values()}
                if keys.isdisjoint(seen):
                    seen.update(keys)
                    groups.append(g)
                    break
            else:
                raise ValueError("No disjoint graph")
        for f, n in ((lambda x: x.value, 12), (lambda x: x.support(), 24), (lambda x: x.query[1], 2)):
            counts = Counter(f(g["original"]) for g in groups)
            if len(counts) != n or set(counts.values()) != {size//n}:
                raise ValueError("Unbalanced questions")
        result[split] = groups
    return result


def source_keys(stream):
    if len(stream) != WIDTH*98304 or sha256(stream).hexdigest() != PRACTICE:
        raise ValueError("Wrong source")
    return {topology(unpack(stream[i:i+WIDTH]).rows) for i in range(0, len(stream), WIDTH)}


def panels(stream):
    keys = source_keys(stream)
    data = candidates(keys)
    check_stream(data, stream)
    return data


def check_stream(data, stream):
    if len(stream) != WIDTH*98304 or sha256(stream).hexdigest() != PRACTICE:
        raise ValueError("Wrong source")
    reserved = {topology(x.rows) for groups in data.values() for g in groups for x in g.values()}
    for i in range(0, len(stream), WIDTH):
        if topology(unpack(stream[i:i+WIDTH]).rows) in reserved:
            raise ValueError("Practice overlap")


def cases(groups, split):
    start, size = SPLITS[split]
    if len(groups) != size:
        raise ValueError("Wrong family count")
    return [x for i, g in enumerate(groups, start) for x in family(g, i)]


def allocations(n):
    """Yield four case indices in descending tie priority for each decision."""
    if type(n) is not int or n <= 0 or n % 32:
        raise ValueError("Incomplete graph pairs")
    rng = Random(7687)
    for start in range(0, n, 32):
        order = rng.sample(range(4), 4)
        for j in range(8):
            yield tuple(start+8*i+j for i in order)


def select(scores):
    chosen = [0]*len(scores)
    for indices in allocations(len(scores)):
        chosen[max(indices, key=scores.__getitem__)] = 1
    return chosen
