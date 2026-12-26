"""Exhaustive reuse of a frozen 24-record lookup. No learner or training dependencies."""

from collections import Counter
from random import Random

from .structured_teaching import Example, PAYLOAD, VALUES

DEPTHS = (1, 2, 3, 4, 8)
VIEWS = ("original", "key", "relation", "order", "alternative")
BRIDGES = ("teacher", "shift", "shuffle", "zero", "helper", "native")
KEYS = tuple(range(VALUES))


def derangement():
    rng = Random(7610)
    while True:
        p = rng.sample(KEYS, VALUES)
        if all(a != b for a, b in enumerate(p)):
            return tuple(p)


SHUFFLE = derangement()


def calls(groups):
    """Keys of all maps are (graph number, reordered, relation bit, request key)."""
    if len(groups) != 48:
        raise ValueError("Expected two validation blocks")
    result = {}
    for g, group in enumerate(groups):
        rows = group["original"].rows
        if (len(rows) != 24 or Counter(rows) != Counter(group["order"].rows)
                or rows == group["order"].rows):
            raise ValueError("Not a row permutation")
        for order, kind in enumerate(("original", "order")):
            table = group[kind].rows
            codes = {dest: value for _, _, dest, value in table}
            if sorted(codes) != list(KEYS) or sorted(codes.values()) != list(range(PAYLOAD, PAYLOAD+VALUES)):
                raise ValueError("Not a content bijection")
            for rel in (0, 1):
                edges = {src: dest for src, r, dest, _ in table if r == 12+rel}
                if sorted(edges) != list(KEYS) or sorted(edges.values()) != list(KEYS):
                    raise ValueError("Not a relation permutation")
                for key in KEYS:
                    item = Example((key, 12+rel), table, codes[edges[key]])
                    item.support()
                    result[g, order, rel, key] = item
    return result


def reference(items):
    return {k: item.value-PAYLOAD for k, item in items.items()}


def program(i, reverse, key, depth, view, oracle):
    if i not in range(24) or depth not in DEPTHS or view not in VIEWS or key not in KEYS:
        raise ValueError("Unknown program")
    pair = ((i, 0, i % 2), (i+24, 0, (i//2) % 2))
    ops = [pair[(reverse+j) % 2] for j in range(depth)]
    g, _, r = ops[0]
    if view == "key":
        key = (key+1) % VALUES
    elif view == "order":
        ops[0] = g, 1, r
    elif view in ("relation", "alternative"):
        ops[0] = g, 0, 1-r
        if view == "alternative":
            target = oracle[g, 0, r, key]
            key, = [x for x in KEYS if oracle[g, 0, 1-r, x] == target]
    return key, ops


def execute(mapping, key, ops):
    path = []
    for op in ops:
        if key is not None:
            key = mapping[(*op, key)]
        path.append(key)
    return tuple(path)


def solve(items, key, ops):
    path = []
    for op in ops:
        # Independently scan the serialized records, ignoring the stored labels.
        tokens = items[(*op, key)].tokens()
        key, = [tokens[j+3]-PAYLOAD for j in range(2, 98, 4)
                if (tokens[j], tokens[j+1]) == (key, 12+op[2])]
        path.append(key)
    return tuple(path)


def suite(items, depth):
    oracle = reference(items)
    for i in range(24):
        for reverse in (0, 1):
            counts = {name: [] for name in VIEWS}
            for key in KEYS:
                group = {}
                for view in VIEWS:
                    start, ops = program(i, reverse, key, depth, view, oracle)
                    path = execute(oracle, start, ops)
                    if path != solve(items, start, ops):
                        raise ValueError("Oracle disagreement")
                    if view != "original" and ((path[-1] != group["original"][2][-1])
                                               != (view in ("key", "relation"))):
                        raise ValueError("Broken contrast")
                    counts[view].append(path[-1])
                    group[view] = start, ops, path
                yield group
            if any(sorted(xs) != list(KEYS) for xs in counts.values()):
                raise ValueError("Unbalanced outputs")


def boundary(free, helper, native, start, ops, truth):
    """Final-only interventions. Upstream software reads use no answer labels."""
    k = truth[-2]
    keys = dict(teacher=k, shift=(k+1) % VALUES, shuffle=SHUFFLE[k], zero=0,
                helper=execute(helper, start, ops[:-1])[-1], native=execute(native, start, ops[:-1])[-1])
    return {name: free[(*ops[-1], idx)] for name, idx in keys.items()}


def pairs(gold, outputs):
    hits = [x == y for x, y in zip(gold, outputs, strict=True)]
    return dict(exact=int(hits[0]), strict=int(all(hits)),
                edits={name: dict(both=int(hits[0] and hits[j]), flips=int(outputs[0] != outputs[j]))
                       for j, name in enumerate(VIEWS) if j})


def total(rows):
    if isinstance(rows[0], dict):
        return {k: total([r[k] for r in rows]) for k in rows[0]}
    return sum(rows)


def interval(delta):
    # Retain both starting directions, every key and all edits of a graph pair.
    if len(delta) != 576:
        raise ValueError("Incomplete pair block")
    clusters = [sum(delta[i:i+24]) for i in range(0, 576, 24)]
    rng = Random(7610)
    draws = sorted(sum(rng.choices(clusters, k=24)) for _ in range(2000))
    return dict(delta=sum(delta), low=draws[49], high=draws[1949])


def assess(items, free, helper, native):
    if any(set(m) != set(items) or not set(m.values()) <= set(KEYS) | ({None} if m is free else set())
           for m in (free, helper, native)):
        raise ValueError("Invalid read table")
    results = []
    for depth in DEPTHS:
        success, rows, originals, gain = [], [], [], []
        error = [0]*depth
        for group in suite(items, depth):
            gold = [t[-1] for _, _, t in group.values()]
            paths = [execute(free, start, ops) for start, ops, _ in group.values()]
            answers = [p[-1] for p in paths]
            ok = [path == spec[2] for path, spec in zip(paths, group.values(), strict=True)]
            success.append(int(all(ok)))
            originals.append((gold[0], answers[0]))
            if not ok[0]:
                error[next(j for j, v in enumerate(paths[0]) if v != group["original"][2][j])] += 1
            controls = dict(solver=gold, constant=[0]*5, passthrough=[x[0] for x in group.values()],
                            wrong=[(y+1) % VALUES for y in gold])
            if depth > 1:
                bridge = [boundary(free, helper, native, *spec) for spec in group.values()]
                controls.update({k: [x[k] for x in bridge] for k in BRIDGES})
                gain.append(int(controls["teacher"] == gold)-int(answers == gold))
            rows.append(dict(free=pairs(gold, answers), path=int(ok[0]),
                             recovered=int(not ok[0] and answers[0] == gold[0]),
                             malformed=int(answers[0] is None),
                             controls={k: pairs(gold, v) for k, v in controls.items()}))
        record = total(rows)
        if depth == 1:
            initial = success
        else:
            record["teacher_effect"] = interval(gain)
        order = {}
        for j, (a, x) in enumerate(originals):
            if j % 24 < 12:
                b, y = originals[j+12]
                name = "equal" if a == b else "different"
                v = order.setdefault(name, dict(n=0, both=0, flips=0))
                v["n"] += 1
                v["both"] += int(x == a and y == b)
                v["flips"] += int(x != y)
        delta = [b-a for a, b in zip(initial, success, strict=True)]
        record.update(depth=depth, strict_path=sum(success), first_error=error, order=order,
                      lost=delta.count(-1), gained=delta.count(1), change=interval(delta),
                      logical_calls=576*len(VIEWS)*depth)
        results.append(record)
    return results
