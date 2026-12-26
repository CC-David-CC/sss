"""Fresh development graphs to locate changes in dependence after relearning."""

from collections import Counter

from .dnpa_generalization import family
from .reader_address import tables, topology
from .reader_compose import tables as screen
from .structured_rebinding_transfer import exclusions, transfer
from .structured_teaching import graph_at, variants

HISTORIES = ("sham", "four")
WIRINGS = ("sham", "four", "six", "both")
START = 254016


def excluded():
    seen = exclusions()
    seen.update(topology(x.rows) for g in transfer() for x in g.values())
    seen.update(topology(rows) for data in (screen(), tables()) for pairs in data.values() for rows, _ in pairs)
    return seen


def panel():
    seen = excluded()
    data = []
    for i in range(START, START+48):
        for attempt in range(100):
            graph, code = graph_at("validation", i, attempt)
            try:
                keys = family(graph, i, True)
            except ValueError as e:
                if str(e) != "No degree-preserving swap":
                    raise
                continue
            if seen.isdisjoint(keys):
                group = variants(graph, code, i)
                actual = {topology(x.rows) for x in group.values()}
                if not actual.issubset(keys):
                    raise ValueError("Missing edited graph")
                seen.update(keys)
                data.append(group)
                break
        else:
            raise ValueError("Exhausted independent graphs")
    for f, n in ((lambda x: x.support(), 24), (lambda x: x.value, 12), (lambda x: x.query[1], 2)):
        counts = Counter(f(g["original"]) for g in data)
        if len(counts) != n or set(counts.values()) != {48//n}:
            raise ValueError("Unbalanced development families")
    return data
