"""Reserve independent tables for the sealed practice interventions."""

from collections import Counter

from .reader_address import topology
from .reader_recovery import fresh
from .reader_retarget import panel
from .structured_teaching import graph_at, panels, variants


def exclusions():
    practice, recovery = fresh()
    seen = {topology(x.rows) for x in practice}
    for data in (*panels().values(), recovery, panel()):
        seen.update(topology(x.rows) for g in data for x in g.values())
    return seen


def transfer():
    seen = exclusions()
    groups = []
    for i in range(252000, 252096):
        for attempt in range(100):
            graph, code = graph_at("validation", i, attempt)
            try:
                group = variants(graph, code, i)
            except ValueError as e:
                if str(e) != "No degree-preserving swap":
                    raise
                continue
            keys = {topology(x.rows) for x in group.values()}
            if seen.isdisjoint(keys):
                seen.update(keys)
                groups.append(group)
                break
        else:
            raise ValueError("Exhausted candidates")
    for j in range(0, 96, 24):
        rows = [g["original"] for g in groups[j:j+24]]
        for f, n in ((lambda x: x.support(), 24), (lambda x: x.value, 12), (lambda x: x.query[1], 2)):
            counts = Counter(map(f, rows))
            if len(counts) != n or set(counts.values()) != {24//n}:
                raise ValueError("Unbalanced block")
    return groups
