"""Matched streaming one-read batches and disjoint development demonstrations."""

from random import Random

from sss.records import digest
from .reader_address import SEEDS, topology
from .reader_compose import KEYS, SINGLE, Request, functions, solve, training
from .reader_substeps import panels

# Physical segments, and whether one segment may read earlier examples.
ARMS = {"single": (1, False), "masked8": (8, False), "open2": (2, True),
        "open4": (4, True), "open8": (8, True)}
DEPTHS = (1, 3, 7)
READINGS = (0, 96, 288, 576, 1152, 2304)
WIDTH = 8


def order(seed, end):
    """Every 384 updates, expose all 1,536 training queries exactly twice."""
    if seed not in SEEDS or end not in READINGS[1:]:
        raise ValueError("Invalid seed or horizon")
    return grouped(seed, end)


def grouped(seed, end):
    """Same balanced stream for both the screen and the 12,288-update study."""
    if seed not in SEEDS or not 0 < end <= 12288:
        raise ValueError("Unsupported context stream")
    rng = Random(f"prefix-stream-v1/{seed}")
    batches = []
    while len(batches) < end:
        epoch = []
        for base in range(0, 1536, 12):
            ids = rng.sample(range(base, base+12), 12)*2
            for j in (0, 8, 16):
                batch = ids[j:j+8]
                rng.shuffle(batch)
                epoch.append(batch)
        rng.shuffle(epoch)
        batches.extend(epoch)
    return batches[:end]


def example(table, key, op):
    req = Request(table, key, op)
    if req.answer() != solve(functions(table), key, op):
        raise ValueError("Independent solution disagrees")
    return req


def problem():
    """Keep the target and its contrast out of every demonstration pool."""
    source = panels()
    practice = training({"practice": source["practice"]}, True)
    if len(practice) != 1536:
        raise ValueError("Practice changed")
    for i in range(0, 1536, 12):
        same = practice[i:i+12]
        if len({(r.table, r.ops) for r in same}) != 1 or {r.key for r in same} != set(KEYS):
            raise ValueError("Wrong practice grouping")
    reserved = {topology(r) for split in ("validation", "fresh") for r, _ in source[split]}
    if len(reserved) != 96 or any(topology(t) in reserved for t, _ in source["practice"]):
        raise ValueError("Overlapping table families")
    cases = []
    for i, (rows, shuffled) in enumerate(source["fresh"]):
        for op in SINGLE:
            k = (i+5*op[0]) % 12
            neighbor = (k+1) % 12
            target = example(rows, k, op)
            nuisance = example(shuffled, k, op)
            change = example(rows, neighbor, op)
            if nuisance.answer() != target.answer() or change.answer() == target.answer():
                raise ValueError("Invalid intervention")
            demo_keys = [key for key in KEYS if key not in (k, neighbor)]
            rng = Random(f"prefix-demos-v1/{i}/{op[0]}")
            relevant = tuple(example(rows, key, op) for key in rng.sample(demo_keys, 7))
            # Exactly match the payload sequence, using another graph throughout.
            other = source["practice"][(i+11) % 64][0]
            by_symbol = {r.answer(): r for r in (example(other, key, op) for key in KEYS)}
            irrelevant = tuple(by_symbol[r.answer()] for r in relevant)
            if target.answer() in {r.answer() for r in relevant} or len(set(relevant)) != 7:
                raise ValueError("Copied target")
            cases.append((target, nuisance, change, relevant, irrelevant))
    probes = {"none": [r[0] for r in cases], "order": [r[1] for r in cases],
              "key": [r[2] for r in cases]}
    scored = set(probes["none"] + probes["order"] + probes["key"])
    for n in DEPTHS:
        for kind, j in (("related", 3), ("unrelated", 4)):
            tests = []
            for r in cases:
                if scored.intersection(r[j]):
                    raise ValueError("Scored prompt in a demonstration")
                tests.extend((*r[j][:n], r[0]))
            probes[f"{kind}{n}"] = tests
    pins = {k: digest([r.inputs() for r in v]) for k, v in probes.items()}
    pins["practice"] = digest([r.inputs() for r in practice])
    return practice, probes, pins
