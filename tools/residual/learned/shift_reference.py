"""Exact answer coincidences under a reversed two-operation instruction.

This is a table calculation. It does not use a model's emissions or
approximate them on a row-by-row basis. Only aggregate counts leave it.
"""

from collections import Counter
import json

from sss.suites.ascii_school.learned.diagnose import graph_valid, need, program
from sss.suites.ascii_school.reader_compose import KEYS, Request, functions
from sss.suites.ascii_school.structured_teaching import PAYLOAD
from .instructions import validated_bank


MIXED = ((1, 0), (0, 1))
PANELS = ("practice", "validation", "fresh")


def right_shift(rows, requested):
    """Which single cyclic key offset makes a backwards execution end correctly?"""
    need(requested in MIXED, "Expected two different operations")
    graph_valid(rows)
    first, second = requested
    maps = functions(rows)
    found = []
    for key in KEYS:
        answer = Request(rows, key, requested).answer()
        reverse = Request(rows, key, requested[::-1]).answer()
        wrong = maps[second][key]
        need(wrong != maps[first][key], "First reads must differ")
        endpoints = [PAYLOAD+maps[first][(wrong+d) % len(KEYS)] for d in KEYS]
        need(endpoints[0] == reverse and len(set(endpoints)) == len(KEYS)
             and endpoints.count(answer) == 1, "Reversed call is not bijective")
        found.append(endpoints.index(answer))
    return tuple(found)


def count(rows):
    """Each entry in rows holds all starting keys for one complete table."""
    need(rows and all(len(r) == len(KEYS) and all(type(x) is int and x in KEYS for x in r)
                      for r in rows), "Invalid offset panel")
    by_shift = [sum(r.count(d) for r in rows) for d in KEYS]
    total = len(rows)*len(KEYS)
    freq = Counter(r.count(0) for r in rows)
    same_key_edit = sum(d == r[(i+1) % len(r)] == 0 for r in rows for i, d in enumerate(r))
    need(sum(by_shift) == total, "A key earned zero or multiple offsets")
    return dict(n=total, tables=len(rows), hits=by_shift,
                wrong_order_detectable=total-by_shift[0],
                tables_with_hits=len(rows)-freq[0],
                hits_per_table=[freq[i] for i in range(len(KEYS)+1)],
                both_starting_keys=same_key_edit,
                plus_one=dict(retained=0, gained=by_shift[1], lost=by_shift[0],
                              neither=total-by_shift[0]-by_shift[1], changed_ending=total))


def panel(episodes):
    offsets = {order: [] for order in MIXED}
    for ((rows, reordered),) in episodes:
        need(rows != reordered and sorted(rows) == sorted(reordered), "Invalid row permutation")
        for order in MIXED:
            orig = right_shift(rows, order)
            need(orig == right_shift(reordered, order), "Row order changed the function")
            offsets[order].append(orig)
        need([d == 0 for d in offsets[MIXED[0]][-1]] == [d == 0 for d in offsets[MIXED[1]][-1]],
             "Unshifted order equality must be symmetric")
    return {program(order): count(entries) for order, entries in offsets.items()}


def reference(names=PANELS):
    need(names and len(names) == len(set(names)) and all(k in PANELS for k in names),
         "Development tables only")
    return {name: panel(validated_bank(name, True)) for name in names}


if __name__ == "__main__":
    print(json.dumps(reference(), indent=2))
