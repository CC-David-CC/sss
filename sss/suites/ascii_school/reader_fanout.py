"""Two frozen one-call responses control two downstream requests. No training."""

from collections import Counter
from itertools import product
from random import Random

from .reader_chain import KEYS, reference, solve
from .reader_relay import READERS

VIEWS = ("original", "recode_x", "recode_y", "order_x", "order_y", "order_out", "alternate_x", "alternate_y")
WIRES = ("independent", "overlap", "remove_x", "remove_y", "inverted", "permuted")
N = 6912
PAIRS = 576


def requests(bank):
    oracle = reference(bank)
    for (g, o, r, k), value in oracle.items():
        if solve(bank, k, [(g, o, r)]) != (value,):
            raise ValueError("Unmatched solver")
    for g in range(0, 48, 4):
        for a, b, i, j in product((0, 1), (0, 1), KEYS, KEYS):
            x, y = (g, 0, a, i), (g+1, 0, b, j)
            u, = (t for t in KEYS if oracle[g, 0, 1-a, t] == oracle[x])
            v, = (t for t in KEYS if oracle[g+1, 0, 1-b, t] == oracle[y])
            yield ((x, y, 0), ((g, 2, a, i), y, 0), (x, (g+1, 2, b, j), 0),
                   ((g, 1, a, i), y, 0), (x, (g+1, 1, b, j), 0), (x, y, 1),
                   ((g, 0, 1-a, u), y, 0), (x, (g+1, 0, 1-b, v), 0))


def routes(x, y, wiring, px=None, py=None):
    if wiring == "independent":
        return 0, 1
    if wiring == "overlap":
        return y % 2, 1-x % 2
    if wiring == "remove_x":
        return y % 2, 1
    if wiring == "remove_y":
        return 0, 1-x % 2
    if wiring == "inverted":
        return 1-y % 2, x % 2
    if wiring == "permuted":
        return py % 2, 1-px % 2
    raise ValueError("Unknown graph")


def inputs(cases, source):
    # A shift in each request's actual key is a within-view permutation,
    # including the alternative path where the keys were already permuted.
    nxt = {k: source[*k[:-1], (k[-1]+1) % 12] for k in source}
    return [tuple((left[0], o, source[left], source[right], nxt[left], nxt[right])
                  for left, right, o in group) for group in cases]


def expected(cases, truth, overlapping):
    result, census = [], Counter()
    for group in cases:
        paths = []
        for view, (left, right, o) in enumerate(group):
            x, y = truth[left], truth[right]
            g = left[0]
            # Independent of routes() and the execution loop.
            a, b = (y & 1, (x+1) & 1) if overlapping else (0, 1)
            paths.append((x, y, truth[g+2, o, a, x], truth[g+3, o, b, y]))
            for role, value in enumerate(paths[-1]):
                census[g, view, role, value] += 1
            for role, key, bit in ((0, x, a), (1, y, b)):
                census[g, view, 4+role, key, bit] += 1
        for j, p in enumerate(paths[1:], 1):
            changes = tuple(a != b for a, b in zip(p, paths[0], strict=True))
            if changes != (j == 1, j == 2, j == 1 or overlapping and j == 2,
                           j == 2 or overlapping and j == 1):
                raise ValueError("Wrong dependency")
        result.append(tuple(paths))
    if len(result) != N:
        raise ValueError("Incomplete panel")
    for g, view, key in product(range(0, 48, 4), range(8), KEYS):
        if any(census[g, view, role, key] != 48 for role in range(4)):
            raise ValueError("Unbalanced endpoint")
        for role, bit in product(range(2), repeat=2):
            if census[g, view, 4+role, key, bit] != (24 if overlapping else 48*int(role == bit)):
                raise ValueError("Unbalanced request")
    return result


def interval(left, right):
    if any(len(x) != 12 or any(type(n) is not int or not 0 <= n <= PAIRS for n in x)
           for x in (left, right)):
        raise ValueError("Missing quartet")
    diff = [a-b for a, b in zip(left, right)]
    rng = Random(7621)
    draws = sorted(sum(rng.choices(diff, k=12)) for _ in range(2000))
    return dict(delta=sum(diff), low=draws[49], high=draws[1949])


def execute(requests, receiver, wire):
    paths = []
    valid = agreed = actual = 0
    for group in requests:
        result = []
        for g, o, x, y, px, py in group:
            if x is None or y is None or wire == "permuted" and (px is None or py is None):
                result.append((x, y, None, None))
                continue
            a, b = routes(x, y, wire, px, py)
            valid += 1
            agreed += (a == y % 2)+(b == 1-x % 2)
            first, second = receiver[g+2, o, a, x], receiver[g+3, o, b, y]
            actual += int(first is not None and second is not None)
            result.append((x, y, first, second))
        paths.append(result)
    return paths, dict(issued=valid, valid=actual, coincident=agreed)


def score(paths, gold):
    upstream = downstream = complete = all_outputs = 0
    counts = [0]*12
    edits = [[[0, 0, 0, 0] for _ in range(2)] for _ in VIEWS[1:]]
    for i, (group, targets) in enumerate(zip(paths, gold, strict=True)):
        p, t = group[0], targets[0]
        upstream += p[:2] == t[:2]
        downstream += p[2:] == t[2:]
        complete += p == t
        counts[i//PAIRS] += tuple(group) == targets
        all_outputs += all(a[2:] == b[2:] for a, b in zip(group, targets, strict=True))
        for slots, changed, wanted in zip(edits, group[1:], targets[1:], strict=True):
            for j, v in enumerate(slots, 2):
                x, y = p[j], changed[j]
                v[0] += x == t[j] and y == wanted[j]
                valid = x is not None and y is not None
                v[1] += valid and x != y
                v[2] += valid and (x != y) != (t[j] != wanted[j])
                v[3] += not valid
    return dict(upstream=upstream, downstream=downstream, complete=complete, all_outputs=all_outputs,
                strict=sum(counts), quartets=counts,
                edits={k: [dict(both=a, flips=b, wrong_change=c, invalid=d) for a, b, c, d in row]
                       for k, row in zip(VIEWS[1:], edits, strict=True)})


def controls(cases, bank, gold):
    truth = reference(bank)
    result = {}
    for k, source, wire in (("solver", truth, "overlap"), ("inverted", truth, "inverted"),
                            ("constant", dict.fromkeys(bank, 0), "overlap"),
                            ("identity", {key: key[-1] for key in bank}, "overlap")):
        paths, _ = execute(inputs(cases, source), source, wire)
        result[k] = score(paths, gold[1])
    independent, _ = execute(inputs(cases, truth), truth, "independent")
    result["independent"] = score(independent, gold[0])
    if (any(result[k]["strict"] != N for k in ("independent", "solver"))
            or any(result[k]["strict"]*20 > N for k in ("inverted", "constant", "identity"))):
        raise ValueError("Failed controls")
    return result


def assess(bank, caches):
    if set(caches) != set(READERS) or any(set(c) != set(bank) or
            not set(c.values()) <= set(KEYS) | {None} for c in caches.values()):
        raise ValueError("Wrong reader cache")
    cases = list(requests(bank))
    gold = [expected(cases, reference(bank), overlap) for overlap in (False, True)]
    checks = controls(cases, bank, gold)
    rows = []
    for a in READERS:
        req = inputs(cases, caches[a])
        for b in READERS:
            records = {}
            for wire in WIRES:
                paths, counts = execute(req, caches[b], wire)
                overlap = score(paths, gold[1])
                independent = score(paths, gold[0]) if wire in WIRES[:2] else None
                records[wire] = dict(**counts, overlap=overlap, independent=independent)
            rows.append(dict(source=a, receiver=b, wires=records))
    return dict(controls=checks, rows=rows)
