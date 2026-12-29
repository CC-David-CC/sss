"""Development pairs where the first read determines which instruction comes next."""

from dataclasses import dataclass, replace
from functools import lru_cache
from itertools import combinations, product
from random import Random

from ..reader_compose import KEYS, functions
from ..structured_teaching import PAYLOAD, STOP
from .diagnose import need, new_pair

SPLITS = {"practice": 16, "validation": 4, "fresh": 4}
VIEWS = ("base", "switch", "stay", "reverse", "display", "order", "rename", "source")
A, B, C, D = range(4)


def _integer(x, domain):
    return type(x) is int and x in domain


def _complement(keys):
    return tuple(k for k in KEYS if k not in keys)


def _shift(keys, by=1):
    return tuple(sorted((k + by) % len(KEYS) for k in keys))


def orbit(keys):
    """Collapse a set, its complement and all twelve cyclic ID shifts."""
    return min(_shift(side, k) for side in (keys, _complement(keys)) for k in KEYS)


@dataclass(frozen=True)
class Rule:
    """Two displayed (operation, six members) rows. The selector gets both."""
    rows: tuple

    def __post_init__(self):
        need(type(self.rows) is tuple and len(self.rows) == 2, "Expected two alternatives")
        for row in self.rows:
            need(type(row) is tuple and len(row) == 2 and _integer(row[0], (C, D)), "Bad operation")
            keys = row[1]
            need(type(keys) is tuple and len(keys) == 6 and all(_integer(k, KEYS) for k in keys)
                 and keys == tuple(sorted(set(keys))), "Bad membership")
        (a, x), (b, y) = self.rows
        need(a != b and _complement(x) == y, "Each key must select one instruction")

    def action(self, key):
        need(_integer(key, KEYS), "Expected returned key")
        return next(op for op, keys in self.rows if key in keys)


def _maps(rows):
    need(type(rows) is tuple and all(type(row) is tuple and len(row) == 4
                                    and all(type(x) is int for x in row) for row in rows),
         "Expected rows of four integers")
    return _parsed(rows)


@lru_cache(maxsize=256)
def _parsed(rows):
    result = functions(rows)
    codes = {d: v for _, _, d, v in rows}
    need(all(codes[d] == v for _, _, d, v in rows), "Inconsistent destination payload")
    return result


@dataclass(frozen=True)
class Case:
    first_rows: tuple
    second_rows: tuple
    start: int
    first: int
    rule: Rule

    def __post_init__(self):
        need(_integer(self.start, KEYS) and _integer(self.first, (A, B))
             and type(self.rule) is Rule, "Invalid request")
        _maps(self.first_rows)
        _maps(self.second_rows)

    def target(self):
        key = _maps(self.first_rows)[self.first][self.start]
        action = self.rule.action(key)
        return key, action, PAYLOAD + _maps(self.second_rows)[action - C][key]


@lru_cache(maxsize=1)
def _partitions():
    candidates = sorted({orbit(keys) for keys in combinations(KEYS, 6)})
    rng = Random("key-choice-v1/membership")
    rng.shuffle(candidates)
    # Avoid making the lowest ID a marker for the first displayed group.
    return tuple(_shift(keys, rng.choice(KEYS)) for keys in candidates)


@lru_cache(maxsize=1)
def _episodes():
    used, assigned = set(), {}
    choices = iter(_partitions())
    for split, n in SPLITS.items():
        episodes = []
        for _ in range(n):
            i = 641000 + len(used)
            left = new_pair(used, "key-choice-left", i)
            right = new_pair(used, "key-choice-right", i + 1)
            episodes.append((left, right, next(choices)))
        assigned[split] = tuple(episodes)
    return assigned


def episodes(split):
    need(split in SPLITS, "Only development panels are available")
    return _episodes()[split]


def _swap(rows, x, y):
    """Transpose two payload labels everywhere, keeping the edges and codebook bijective."""
    changed = {PAYLOAD + x: PAYLOAD + y, PAYLOAD + y: PAYLOAD + x}
    return tuple((s, r, d, changed.get(v, v)) for s, r, d, v in rows)


def _rotate(rows):
    def move(k):
        return (k + 1) % len(KEYS)
    return tuple((move(s), r, move(d), PAYLOAD + move(v - PAYLOAD)) for s, r, d, v in rows)


@lru_cache(maxsize=64)
def _partners(side, maps):
    """A bijection across the boundary without an answer collision in either polarity."""
    other = _complement(side)
    left, right = maps

    def match(i, used):
        if i == len(side):
            return used
        x = side[i]
        for y in other:
            if y not in used and left[x] != right[y] and right[x] != left[y]:
                answer = match(i + 1, (*used, y))
                if answer is not None:
                    return answer
        return None

    paired = match(0, ())
    need(paired is not None, "Missing cross-group pairing")
    opposite = dict(zip(side + paired, paired + side))
    same = {x: keys[(i + 1) % 6] for keys in (side, other) for i, x in enumerate(keys)}
    return tuple((opposite[k], same[k]) for k in KEYS)


def contrasts(episode, start, first, polarity, display):
    """Eight views of one task. Each mapping is defined without any model outputs."""
    (left, left_order), (right, right_order), side = episode
    need(all(_integer(bit, (0, 1)) for bit in (polarity, display)), "Expected binary switches")
    rows = ((C + polarity, side), (D - polarity, _complement(side)))
    rule = Rule(rows[::-1] if display else rows)
    base = Case(left, right, start, first, rule)
    key, _, _ = base.target()
    switch, stay = _partners(side, _maps(right))[key]
    alt = _maps(left)[1 - first].index(key)
    rotated = Rule(tuple((op, _shift(keys)) for op, keys in rule.rows))
    return dict(
        base=base,
        switch=replace(base, first_rows=_swap(left, key, switch)),
        stay=replace(base, first_rows=_swap(left, key, stay)),
        reverse=replace(base, rule=Rule(tuple((C + D - op, keys) for op, keys in rule.rows))),
        display=replace(base, rule=Rule(rule.rows[::-1])),
        order=replace(base, first_rows=left_order, second_rows=right_order),
        rename=Case(_rotate(left), _rotate(right), (start + 1) % len(KEYS), first, rotated),
        source=replace(base, first=1 - first, start=alt),
    )


def groups(split):
    for episode in episodes(split):
        for args in product(KEYS, (A, B), range(2), range(2)):
            yield contrasts(episode, *args)


@dataclass(frozen=True)
class Attempt:
    """Decoded valid values, or None after an invalid decision or stopped pair."""
    key: int | None
    action: int | None
    answer: int | None

    def __post_init__(self):
        need(self.key is None or _integer(self.key, KEYS), "Bad read key")
        need(self.action is None or (self.key is not None and _integer(self.action, (C, D))),
             "Unreachable instruction")
        need(self.answer is None or (self.action is not None and
             _integer(self.answer, range(PAYLOAD, PAYLOAD + len(KEYS)))), "Unreachable answer")

    @property
    def reads(self):
        return 1 + int(self.action is not None)


def _symbol(pair, offset):
    if (type(pair) is tuple and len(pair) == 2
            and _integer(pair[0], range(offset, offset + len(KEYS)))
            and _integer(pair[1], (STOP,))):
        return pair[0]
    return None


def supplied_reader(rows, key, operation):
    """Exact software control using the usual key and final token ranges."""
    need(_integer(key, KEYS) and _integer(operation, range(4)), "Unexecutable read")
    value = _maps(rows)[operation % 2][key]
    return value + (PAYLOAD if operation >= C else 0), STOP


def execute(case, read, select, *, channel="real"):
    """Only the selector's view can change. No fallback, label repair or retry."""
    need(channel in ("real", "denied", "shifted"), "Unknown selector intervention")
    key = _symbol(read(case.first_rows, case.start, case.first), 0)
    if key is None:
        return Attempt(None, None, None)
    visible = {"real": key, "denied": None, "shifted": (key + 1) % len(KEYS)}
    action = select(case.rule, visible[channel])
    if not _integer(action, (C, D)):
        return Attempt(key, None, None)
    answer = _symbol(read(case.second_rows, key, action), PAYLOAD)
    return Attempt(key, action, answer)


def score(case, attempt):
    """Keep correct answers from wrong paths separate from fully correct executions."""
    key, action, answer = case.target()
    return dict(
        key=attempt.key == key,
        instruction=attempt.action == action,
        follows=attempt.key is not None and attempt.action == case.rule.action(attempt.key),
        answer=attempt.answer == answer,
        path=attempt == Attempt(key, action, answer),
        reads=attempt.reads,
    )
