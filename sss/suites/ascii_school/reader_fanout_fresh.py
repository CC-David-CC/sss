"""Frozen second panel for testing the same supplied wiring on new content."""

from dataclasses import replace
from random import Random

from .reader_address import tables as address, topology
from .reader_compose import tables as screen
from .reader_relay import fresh
from .structured_teaching import encode, graph_at


def panel():
    seen = {topology(rows) for data in (screen(), address()) for pairs in data.values() for rows, _ in pairs}
    seen.update(topology(g["original"].rows) for g in fresh())
    groups = []
    for index in range(230016, 230064):
        for attempt in range(100):
            graph, values = graph_at("validation", index, attempt)
            if graph.topology() not in seen:
                break
        else:
            raise ValueError("No fresh graph")
        original = encode(graph, values)
        rows = tuple(Random(f"fanout-2/{index}").sample(original.rows, 24))
        if topology(rows) != graph.topology() or rows == original.rows:
            raise ValueError("Bad order change")
        groups.append(dict(original=original, order=replace(original, rows=rows)))
        seen.add(graph.topology())
    return groups


PANEL = "104af4eefb001683727b312ffbb0a2697635f8e458d01f73c2ff4fc606fd1ced"
