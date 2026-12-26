"""Separate one-pass practice from the two development assessments."""

from random import Random

from .dnpa_generalization import family
from .reader_address import tables, topology
from .reader_compose import tables as screen
from .structured_teaching import encode, graph_at, panels, variants

ARMS = ("sham", "four", "six", "both", "substitute", "permuted")
READERS = ("packet_route", "repeat", "packet_baseline", "sequence_route")
STEPS = (0, 24, 96)


def fresh():
    seen = {topology(rows) for data in (screen(), tables()) for pairs in data.values() for rows, _ in pairs}
    for panel in panels().values():
        for group in panel:
            seen.update(topology(x.rows) for x in group.values())
    practice, validation = [], []
    for split, start, size in (("practice", 245016, 768), ("validation", 247008, 48)):
        for i in range(start, start+size):
            for attempt in range(100):
                g, code = graph_at(split, i, attempt)
                try:
                    keys = family(g, i, split == "validation")
                except ValueError as e:
                    if str(e) != "No degree-preserving swap":
                        raise
                    continue
                if seen.isdisjoint(keys):
                    seen.update(keys)
                    break
            else:
                raise ValueError("Exhausted disjoint families")
            if split == "practice":
                practice.append(encode(g, code))
            else:
                validation.append(variants(g, code, i))
    return Random(7661).sample(practice, 768), validation
