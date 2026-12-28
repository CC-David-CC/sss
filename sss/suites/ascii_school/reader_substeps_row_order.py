"""Regenerate paired training batches while changing only record positions."""

from functools import lru_cache
from random import Random

from sss.records import digest
from .reader_address import SEEDS, tables
from .reader_compose import KEYS, OMIT, Request, functions, program_set, training

FORK = 147_456
STEP = 12_288
ENDS = tuple(FORK+k*STEP for k in range(1, 5))
ARMS = ("original", "fixed", "varying")
COMPOSITION = 24_576
BATCH = 8
BATCHES_PER_PASS = 2304//BATCH
INITIAL = (FORK-COMPOSITION)//BATCHES_PER_PASS
WIDTH = len(KEYS)*len(program_set(False))
DESIGN = "row-order-1"
PLAN = "c9ac349a60e3ca2d94d9c22ed524296c0139243873d3440972688ccfe97d712b"


def check(ok, text):
    if not ok:
        raise ValueError(text)


def epoch(cursor):
    """Cursor counts completed updates. The return value is the next zero-based pass."""
    check(type(cursor) is int and FORK <= cursor < ENDS[-1], "Outside the follow-up")
    return (cursor-COMPOSITION)//BATCHES_PER_PASS


def layout(arm, cursor):
    index = epoch(cursor)
    check(arm in ARMS, "Unknown row order")
    return None if arm == "original" else INITIAL if arm == "fixed" else index


def permutation(table, index):
    check(type(table) is int and 0 <= table < 64 and type(index) is int
          and INITIAL <= index <= epoch(ENDS[-1]-1), "Unknown table or pass")
    return tuple(Random(f"{DESIGN}/{table}/{index}").sample(range(24), 24))


def layouts(pairs):
    """Reject a collision before any training. Never resample based on a score."""
    check(len(pairs) == 64 and all(len(v) == 2 for v in pairs), "Expected 64 training tables")
    seen, result = [], {}
    for rows, held in pairs:
        check(rows != held and functions(rows) == functions(held)
              and sorted(held) == sorted(rows), "Invalid held order")
        seen.append({rows, held})
    for index in range(INITIAL, epoch(ENDS[-1]-1)+1):
        panel = []
        for table, (rows, _) in enumerate(pairs):
            order = permutation(table, index)
            check(tuple(sorted(order)) == tuple(range(24)), "Not a permutation")
            shown = tuple(rows[i] for i in order)
            check(shown not in seen[table], "Repeated or reserved presentation")
            seen[table].add(shown)
            panel.append(shown)
        result[index] = tuple(panel)
    return result


@lru_cache(maxsize=1)
def _practice():
    pairs = tables()["practice"]
    requests = tuple(training(dict(practice=pairs), False, OMIT))
    check(len(requests) == len(pairs)*WIDTH == 2304, "Wrong practice size")
    for i, r in enumerate(requests):
        check(r.table == pairs[i//WIDTH][0] and r.ops in program_set(False) and r.ops != OMIT,
              "Wrong practice order")
    return requests, layouts(pairs)


@lru_cache(maxsize=3)
def _indices(seed):
    """Replay the original composition RNG through the partial pass at the fork."""
    rng = Random(seed)
    stop = ENDS[-1]-COMPOSITION
    output = []
    for start in range(0, stop, BATCHES_PER_PASS):
        order = rng.sample(range(2304), 2304)
        for i in range(max(0, FORK-COMPOSITION-start), min(BATCHES_PER_PASS, stop-start)):
            output.append(tuple(order[i*BATCH:(i+1)*BATCH]))
    check(len(output) == ENDS[-1]-FORK, "Incomplete batch schedule")
    return tuple(output)


def indices(seed, cursor):
    epoch(cursor)
    check(type(seed) is int and seed in SEEDS, "Unknown seed")
    return _indices(seed)[cursor-FORK]


def present(seed, arm, cursor, ids):
    """Return inputs in exactly the order of the eight scheduled requests."""
    index = layout(arm, cursor)
    check(type(ids) in (tuple, list) and len(ids) == BATCH and all(type(i) is int for i in ids)
          and tuple(ids) == indices(seed, cursor), "Changed requests or batch order")
    base, choices = _practice()
    result = []
    for i in ids:
        old = base[i]
        if index is None:
            result.append(old)
            continue
        new = Request(choices[index][i//WIDTH], old.key, old.ops)
        check(tuple(old.table[j] for j in old.trace()) == tuple(new.table[j] for j in new.trace())
              and old.answer() == new.answer(), "Changed task")
        result.append(new)
    return tuple(result)


def manifest(seed, arm, end):
    """Public digests of shared examples and their actual ordered layouts."""
    check(type(end) is int and end in ENDS, "Unknown follow-up block")
    start = end-STEP
    ids = [indices(seed, t) for t in range(start, end)]
    base, banks = _practice()
    used = {}
    for t in range(start, end):
        tag = layout(arm, t)
        if tag not in used:
            rows = banks[tag] if tag is not None else tuple(r.table for r in base[::WIDTH])
            used[tag] = digest(rows)
    blocks = [(t, used[layout(arm, t)]) for t in range(start, end)
              if t == start or epoch(t-1) != epoch(t)]
    return dict(design=DESIGN, protocol=PLAN, seed=seed, arm=arm, start=start, end=end,
                requests=STEP*BATCH, positions=STEP*BATCH*100, batches=digest(ids),
                practice=digest([r.inputs() for r in base]), layouts=digest(blocks),
                first=blocks[0][1], last=blocks[-1][1], distinct=len(set(used.values())))
