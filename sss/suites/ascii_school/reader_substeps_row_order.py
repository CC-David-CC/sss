"""Regenerate paired training batches while changing only record positions."""

from dataclasses import dataclass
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


def permutation(table, index):
    check(type(table) is int and 0 <= table < 64 and type(index) is int
          and INITIAL <= index <= epoch(ENDS[-1]-1), "Unknown table or pass")
    return _shuffle(table, index)


def _shuffle(table, index):
    return tuple(Random(f"{DESIGN}/{table}/{index}").sample(range(24), 24))


def layouts(pairs):
    """Reject a collision before any training. Never resample based on a score."""
    return _layouts(pairs, epoch(ENDS[-1]-1), permutation)


def _layouts(pairs, last, shuffle):
    check(len(pairs) == 64 and all(len(v) == 2 for v in pairs), "Expected 64 training tables")
    seen, result = [], {}
    for rows, held in pairs:
        check(rows != held and functions(rows) == functions(held)
              and sorted(held) == sorted(rows), "Invalid held order")
        seen.append({rows, held})
    for index in range(INITIAL, last+1):
        panel = []
        for table, (rows, _) in enumerate(pairs):
            order = shuffle(table, index)
            check(tuple(sorted(order)) == tuple(range(24)), "Not a permutation")
            shown = tuple(rows[i] for i in order)
            check(shown not in seen[table], "Repeated or reserved presentation")
            seen[table].add(shown)
            panel.append(shown)
        result[index] = tuple(panel)
    return result


def _schedule(seed, begin, end):
    rng = Random(seed)
    stop = end-COMPOSITION
    output = []
    for start in range(0, stop, BATCHES_PER_PASS):
        order = rng.sample(range(2304), 2304)
        for i in range(max(0, begin-COMPOSITION-start), min(BATCHES_PER_PASS, stop-start)):
            output.append(tuple(order[i*BATCH:(i+1)*BATCH]))
    check(len(output) == end-begin, "Incomplete batch schedule")
    return tuple(output)


@lru_cache(maxsize=2)
def _banks(end):
    pairs = tables()["practice"]
    requests = tuple(training(dict(practice=pairs), False, OMIT))
    check(len(requests) == len(pairs)*WIDTH == 2304, "Wrong practice size")
    for i, r in enumerate(requests):
        check(r.table == pairs[i//WIDTH][0] and r.ops in program_set(False) and r.ops != OMIT,
              "Wrong practice order")
    if end == ENDS[-1]:
        return requests, layouts(pairs)
    # Rebuild all earlier frames too, so a collision across the boundary fails.
    return requests, _layouts(pairs, (end-1-COMPOSITION)//BATCHES_PER_PASS, _shuffle)


@dataclass(frozen=True)
class Window:
    """Use absolute layout epochs even when a continuation starts mid-pass."""

    begin: int
    ends: tuple[int, ...]
    protocol: str

    def epoch(self, cursor):
        """Cursor counts completed updates. The return value is the next zero-based pass."""
        check(type(cursor) is int and self.begin <= cursor < self.ends[-1], "Outside the follow-up")
        return (cursor-COMPOSITION)//BATCHES_PER_PASS

    def layout(self, arm, cursor):
        index = self.epoch(cursor)
        check(arm in ARMS, "Unknown row order")
        return None if arm == "original" else INITIAL if arm == "fixed" else index

    @lru_cache(maxsize=6)
    def _indices(self, seed):
        return _schedule(seed, self.begin, self.ends[-1])

    def indices(self, seed, cursor):
        self.epoch(cursor)
        check(type(seed) is int and seed in SEEDS, "Unknown seed")
        return self._indices(seed)[cursor-self.begin]

    def present(self, seed, arm, cursor, ids):
        """Return inputs in exactly the order of the eight scheduled requests."""
        index = self.layout(arm, cursor)
        check(type(ids) in (tuple, list) and len(ids) == BATCH and all(type(i) is int for i in ids)
              and tuple(ids) == self.indices(seed, cursor), "Changed requests or batch order")
        base, choices = _banks(self.ends[-1])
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

    def manifest(self, seed, arm, end):
        """Public digests of shared examples and their actual ordered layouts."""
        check(type(end) is int and end in self.ends, "Unknown follow-up block")
        start = end-STEP
        ids = [self.indices(seed, t) for t in range(start, end)]
        base, banks = _banks(self.ends[-1])
        used = {}
        for t in range(start, end):
            tag = self.layout(arm, t)
            if tag not in used:
                rows = banks[tag] if tag is not None else tuple(r.table for r in base[::WIDTH])
                used[tag] = digest(rows)
        blocks = [(t, used[self.layout(arm, t)]) for t in range(start, end)
                  if t == start or self.epoch(t-1) != self.epoch(t)]
        return dict(design=DESIGN, protocol=self.protocol, seed=seed, arm=arm, start=start, end=end,
                    requests=STEP*BATCH, positions=STEP*BATCH*100, batches=digest(ids),
                    practice=digest([r.inputs() for r in base]), layouts=digest(blocks),
                    first=blocks[0][1], last=blocks[-1][1], distinct=len(set(used.values())))


# The first protocol keeps the original cursor limits and public interface.
INITIAL_WINDOW = Window(FORK, ENDS, PLAN)
epoch = INITIAL_WINDOW.epoch
layout = INITIAL_WINDOW.layout
indices = INITIAL_WINDOW.indices
present = INITIAL_WINDOW.present
manifest = INITIAL_WINDOW.manifest


def _practice():
    return _banks(ENDS[-1])
