"""Independent one-operation tables for the address and value replication."""

from random import Random

from .dnpa_pairs import Table
from .reader_compose import functions, tables as screen
from .structured_teaching import encode, graph_at

SEEDS = (7612, 7613, 7614)
CELLS = ("packet_route", "sequence_route", "sequence_payload", "packet_route_shift",
         "sequence_route_shift", "sequence_payload_shift", "packet_baseline",
         "sequence_baseline", "sequence_relation", "sequence_relation_shift")


def rotation(seed):
    i = SEEDS.index(seed)
    return CELLS[i:]+CELLS[:i]


def order(seed):
    if seed not in SEEDS:
        raise ValueError("Unknown seed")
    rng = Random(seed)
    return [i for _ in range(12) for i in rng.sample(range(1536), 1536)]


def topology(rows):
    facts = tuple((s, r-12, d) for s, r, d, _ in rows)
    return Table(facts, 0, ((0,), (1,))).topology()


def tables():
    prior = screen()
    seen = {topology(rows) for family in prior.values() for rows, _ in family}
    data = {}
    for name, start, count in (("practice", 210000, 64), ("validation", 212016, 48)):
        pairs = []
        for i in range(start, start+count):
            for attempt in range(100):
                graph, codes = graph_at(name, i, attempt)
                pin = graph.topology()
                if pin not in seen:
                    break
            else:
                raise ValueError("Repeated graph")
            rows = encode(graph, codes).rows
            other = tuple(Random(f"address-1/{name}/{i}").sample(rows, 24))
            if rows == other or functions(rows) != functions(other) or topology(other) != pin:
                raise ValueError("Invalid reordering")
            seen.add(pin)
            pairs.append((rows, other))
        data[name] = tuple(pairs)
    return data
