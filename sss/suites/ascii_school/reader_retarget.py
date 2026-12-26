"""Unused development tables for the two-address repair experiment."""

from collections import Counter

from .dnpa_generalization import family
from .reader_address import tables, topology
from .reader_compose import tables as screen
from .reader_crossing import family as crossing
from .reader_recovery import fresh
from .structured_teaching import graph_at, panels, variants

START = 249000
SELECTORS = ("native", "helper")
MODES = ("single", "shift", "dual", "offset", "stale")
ARMS = ("free", "same", "cross", "recipient", "pair", "placebo",
        *(s+"_"+m for s in SELECTORS for m in MODES))


def panel():
    seen = {topology(rows) for data in (screen(), tables()) for pairs in data.values() for rows, _ in pairs}
    practice, validation = fresh()
    seen.update(topology(x.rows) for x in practice)
    for data in (*panels().values(), validation):
        seen.update(topology(x.rows) for g in data for x in g.values())
    groups = []
    for i in range(START, START+48):
        for attempt in range(100):
            graph, codes = graph_at("validation", i, attempt)
            try:
                keys = family(graph, i, True)
            except ValueError as e:
                if str(e) != "No degree-preserving swap":
                    raise
                continue
            if keys.isdisjoint(seen):
                seen.update(keys)
                groups.append(variants(graph, codes, i))
                break
        else:
            raise ValueError("No disjoint family")
    for f, n in ((lambda x: x.support(), 24), (lambda x: x.value, 12), (lambda x: x.query[1], 2)):
        counts = Counter(f(g["original"]) for g in groups)
        if len(counts) != n or set(counts.values()) != {48//n}:
            raise ValueError("Unbalanced panel")
    return groups


def cases(groups):
    return [x for i, g in enumerate(groups, START) for x in crossing(g, i)]


def comparisons():
    for s in SELECTORS:
        for other in ("cross", s+"_shift"):
            yield s+"_single", other
        for other in ("cross", s+"_single", s+"_offset"):
            yield s+"_dual", other
    for other in ("cross", "recipient", "placebo"):
        yield "pair", other
    yield "helper_dual", "native_dual"
