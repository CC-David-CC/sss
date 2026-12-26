"""Fresh development graphs for swapping independently learned lookup modules."""

from dataclasses import replace
from hashlib import sha256
from random import Random

from .reader_address import tables as address, topology
from .reader_chain import DEPTHS, KEYS, VIEWS, calls, solve, suite
from .reader_compose import tables as screen
from .structured_schedule import WIDTH, unpack
from .structured_teaching import PAYLOAD, encode, graph_at

PRACTICE = "6ef2c455201889f6df60d616f7674b8461b8f2a16242cf3e839b362bf25010e6"
EDITS = (*VIEWS, "payload")
READERS = ("repeat", "new", "packet_baseline", "packet_route", "sequence_baseline", "sequence_route")


def fresh():
    seen = {topology(rows) for data in (screen(), address()) for pairs in data.values() for rows, _ in pairs}
    groups = []
    for i in range(220008, 220056):
        for attempt in range(100):
            graph, payload = graph_at("validation", i, attempt)
            if graph.topology() not in seen:
                break
        else:
            raise ValueError("Graph exhaustion")
        e = encode(graph, payload)
        rows = tuple(Random(f"relay-1/{i}").sample(e.rows, 24))
        if topology(rows) != graph.topology():
            raise ValueError("Changed topology")
        seen.add(graph.topology())
        groups.append(dict(original=e, order=replace(e, rows=rows)))
    return groups


def disjoint(groups, stream):
    if sha256(stream).hexdigest() != PRACTICE or len(stream) != WIDTH*98304:
        raise ValueError("Wrong practice stream")
    held = {topology(g["original"].rows) for g in groups}
    if len(held) != 48:
        raise ValueError("Repeated validation graph")
    for i in range(0, len(stream), WIDTH):
        if topology(unpack(stream[i:i+WIDTH]).rows) in held:
            raise ValueError("Practice overlap")


def recode(example):
    def shift(n):
        return PAYLOAD+(n-PAYLOAD+1) % len(KEYS)

    return replace(example, rows=tuple((s, r, d, shift(v)) for s, r, d, v in example.rows),
                   value=shift(example.value))


def items(groups):
    original = calls(groups)
    other = calls([{k: recode(v) for k, v in g.items()} for g in groups])
    return original | {(g, order+2, r, k): e for (g, order, r, k), e in other.items()}


def programs(bank, depth):
    """Only the first invocation reads the edited payload table."""
    if depth not in DEPTHS:
        raise ValueError("Unknown depth")
    counts = []
    for group in suite(bank, depth):
        start, ops, original = group["original"]
        g, _, rel = ops[0]
        changed = [(g, 2, rel), *ops[1:]]
        truth = solve(bank, start, changed)
        k = start
        for op, expected in zip(changed, truth, strict=True):
            k = bank[*op, k].value-PAYLOAD
            if k != expected:
                raise ValueError("Wrong recoding")
        if any(a == b for a, b in zip(truth, original, strict=True)):
            raise ValueError("Failed permutation contrast")
        counts.append(truth[-1])
        if len(counts) == len(KEYS):
            if sorted(counts) != list(KEYS):
                raise ValueError("Unbalanced recoding")
            counts.clear()
        yield group | {"payload": (start, changed, truth)}


def alternate(readers, key, ops):
    result = []
    for j, op in enumerate(ops):
        if key is not None:
            key = readers[j % 2][*op, key]
        result.append(key)
    return tuple(result)


def pairs(gold, outputs):
    if len(gold) != len(EDITS) or len(outputs) != len(EDITS):
        raise ValueError("Incomplete relay contrast")
    hits = [x == y for x, y in zip(gold, outputs, strict=True)]
    return dict(exact=int(hits[0]), strict=int(all(hits)),
                edits={k: dict(both=int(hits[0] and hits[i]), flips=int(outputs[0] != outputs[i]))
                       for i, k in enumerate(EDITS) if i})


def directions(originals):
    if len(originals) != 576:
        raise ValueError("Unpaired directions")
    result = {k: dict(n=0, both=0, flips=0) for k in ("equal", "different")}
    for j, (a, x) in enumerate(originals):
        if j % 24 < 12:
            b, y = originals[j+12]
            row = result["equal" if a == b else "different"]
            row["n"] += 1
            row["both"] += int(x == a and y == b)
            row["flips"] += int(x != y)
    return result


def evaluate(groups, readers, depth):
    from .reader_chain import SHUFFLE, total

    flags, records, originals = [], [], []
    errors = [0]*depth
    for group in groups:
        if tuple(group) != EDITS:
            raise ValueError("Missing edit")
        cases = list(group.values())
        truth = [spec[2] for spec in cases]
        paths = [alternate(readers, key, ops) for key, ops, _ in cases]
        gold, outputs = [x[-1] for x in truth], [x[-1] for x in paths]
        originals.append((gold[0], outputs[0]))
        flags.append(int(paths == truth))
        if paths[0] != truth[0]:
            errors[next(j for j, x in enumerate(paths[0]) if x != truth[0][j])] += 1
        controls = dict(solver=gold, constant=[0]*len(cases), passthrough=[c[0] for c in cases],
                        wrong=[(y+1) % 12 for y in gold])
        if depth > 1:
            last = readers[(depth-1) % 2]
            for name in ("teacher", "shift", "shuffle", "zero"):
                controls[name] = []
            for _, ops, correct in cases:
                k = correct[-2]
                for name, value in (("teacher", k), ("shift", (k+1) % 12), ("shuffle", SHUFFLE[k]), ("zero", 0)):
                    controls[name].append(last[*ops[-1], value])
        records.append(dict(free=pairs(gold, outputs), path=int(paths[0] == truth[0]),
                            recovered=int(paths[0] != truth[0] and outputs[0] == gold[0]),
                            malformed=int(outputs[0] is None),
                            controls={k: pairs(gold, v) for k, v in controls.items()}))
    return dict(depth=depth, strict_path=sum(flags), first_error=errors, order=directions(originals),
                logical_calls=576*depth*len(EDITS), **total(records)), flags


def assess(bank, caches):
    from .reader_chain import interval

    if set(caches) != set(READERS) or any(set(v) != set(bank) or not set(v.values()) <= set(KEYS) | {None}
                                         for v in caches.values()):
        raise ValueError("Missing or malformed cache")
    rows = []
    for depth in DEPTHS:
        groups = list(programs(bank, depth))
        for a in READERS:
            for b in (a, *(name for name in READERS if name != a)):
                result, flags = evaluate(groups, (caches[a], caches[b]), depth)
                if a == b:
                    anchor = flags
                diff = [x-y for x, y in zip(flags, anchor, strict=True)]
                rows.append(dict(first=a, second=b, held=sum(flags)-diff.count(1), lost=diff.count(-1),
                                 gained=diff.count(1), change=interval(diff), **result))
    return rows
