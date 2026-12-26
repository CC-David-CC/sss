"""A fresh crossed panel for testing stale record erasure on frozen readers."""

from collections import Counter

from .reader_address import topology
from .reader_budget import candidates, check_stream, source_keys
from .reader_compensation import excluded, panel as compensation
from .reader_crossing import family
from .reader_fanout_fresh import panel as fanout
from .reader_relay import fresh as relay
from .structured_teaching import graph_at, variants

START = 260016
SIZE = 48


def build(keys):
    reserved = excluded() | keys
    for groups in (compensation(), relay(), fanout(), *candidates(keys).values()):
        reserved.update(topology(x.rows) for g in groups for x in g.values())
    result = []
    for i in range(START, START+SIZE):
        for attempt in range(100):
            graph, code = graph_at("validation", i, attempt)
            try:
                group = variants(graph, code, i)
            except ValueError as e:
                if str(e) != "No degree-preserving swap":
                    raise
                continue
            edits = {topology(x.rows) for x in group.values()}
            if edits.isdisjoint(reserved):
                result.append(group)
                reserved.update(edits)
                break
        else:
            raise ValueError("No fresh graph")
    for field, n in ((lambda e: e.value, 12), (lambda e: e.support(), 24), (lambda e: e.query[1], 2)):
        counts = Counter(field(g["original"]) for g in result)
        if len(counts) != n or set(counts.values()) != {SIZE//n}:
            raise ValueError("Unbalanced questions")
    return result


def panel(stream):
    groups = build(source_keys(stream))
    check_stream({"erasure": groups}, stream)
    return groups


def cases(groups):
    if len(groups) != SIZE:
        raise ValueError("Wrong panel size")
    return [x for i, g in enumerate(groups, START) for x in family(g, i)]
