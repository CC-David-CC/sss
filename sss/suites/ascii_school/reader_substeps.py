"""Practice curricula and separate development tables for staged reading."""

from random import Random

from .reader_address import SEEDS, screen, tables, topology
from .reader_compose import KEYS, SINGLE, functions, solve
from .structured_teaching import ASK, PAYLOAD, STOP, encode, graph_at

SCHEDULES = ("staged", "direct", "interleaved")
READINGS = (0, 96, 288, 576, 1152, 1728, 2304, 3072, 4608, 6144, 9216, 12288,
            *range(15360, 49153, 3072))
ENDPOINTS = (12288, 24576, 36864, 49152)
FIELDS = (ASK, 29, 30)
SIZES = {"V": 1536, "F": 4608, "C": 2304}


def tasks(schedule):
    if schedule == "staged":
        return "V"*12288+"F"*12288+"C"*24576
    if schedule == "direct":
        return "C"*49152
    if schedule == "interleaved":
        return "VFCC"*12288
    raise ValueError("Unknown schedule")


def batches(seed, schedule, end):
    """Regenerate each task's stream from the origin, including partial epochs."""
    if seed not in SEEDS or end not in ENDPOINTS:
        raise ValueError("Invalid seed or boundary")
    rng = {t: Random(seed) for t in SIZES}
    draws = {t: iter(()) for t in SIZES}
    out = []
    for task in tasks(schedule)[:end]:
        indices = next(draws[task], None)
        if indices is None:
            count = SIZES[task]
            order = rng[task].sample(range(count), count)
            draws[task] = iter(zip(*[iter(order)]*8, strict=True))
            indices = next(draws[task])
        out.append((task, indices))
    return out


def panels():
    """Keep both earlier splits byte-for-byte and reserve new whole graphs."""
    data = tables()
    seen = {topology(rows) for bank in (screen(), data) for split in bank.values() for rows, _ in split}
    fresh = []
    for i in range(240000, 240048):
        for attempt in range(100):
            graph, payload = graph_at("validation", i, attempt)
            if graph.topology() not in seen:
                break
        else:
            raise ValueError("No unseen graph")
        rows = encode(graph, payload).rows
        other = tuple(Random(f"substeps-1/{i}").sample(rows, 24))
        if (other == rows or topology(other) != graph.topology()
                or functions(other) != functions(rows)):
            raise ValueError("Bad nuisance edit")
        seen.add(graph.topology())
        fresh.append((rows, other))
    return dict(data, fresh=tuple(fresh))


def field(request, prompt):
    """The destination and the next lookup key use the same alphabet."""
    if request.ops not in SINGLE or prompt not in FIELDS:
        raise ValueError("Expected a single read and a registered field")
    row, = request.trace()
    _, _, destination, value = request.table[row]
    if value != solve(functions(request.table), request.key, request.ops):
        raise ValueError("Oracle disagreement")
    tokens, _ = request.inputs()
    symbol = {ASK: value, 29: destination, 30: value-PAYLOAD}[prompt]
    return (*tokens[:-1], prompt), (symbol, STOP)


def emitted_key(symbol, stop, prompt):
    """Return no address on an invalid free read. Never infer a missing stop."""
    if prompt not in (ASK, 30):
        raise ValueError("Destination IDs are not bridge keys")
    key = symbol-PAYLOAD if prompt == ASK else symbol
    return key if stop == STOP and key in KEYS else None
