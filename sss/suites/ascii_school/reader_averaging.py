"""Training-only, equal-work views for the 30M update capacity check."""

from random import Random

from sss.records import digest
from .reader_address import SEEDS, tables, topology
from .reader_compose import KEYS, OMIT, Request, functions, solve, training
from .structured_teaching import PAYLOAD

PRACTICE = "8d31edfe65bfab772ae38d232521793ecc52f579042cf53e5bf2e79293341fc3"
STEPS = 96
WIDTH = 8


def variants(pair, mapping):
    """Shuffle facts or apply a change of names to both reads, including the payload."""
    rows, shuffled = pair
    if sorted(mapping) != list(KEYS) or any(i == j for i, j in enumerate(mapping)):
        raise ValueError("Expected a derangement of the key alphabet")
    renamed = tuple((mapping[s], r, mapping[d], PAYLOAD + mapping[v-PAYLOAD])
                    for s, r, d, v in rows)
    if (rows == shuffled or sorted(rows) != sorted(shuffled)
            or topology(renamed) != topology(rows)):
        raise ValueError("Broken view")
    maps = functions(rows)
    other = functions(renamed)
    if any(other[r][mapping[k]] != mapping[maps[r][k]] for r in (0, 1) for k in KEYS):
        raise ValueError("Changed operation")
    return shuffled, renamed


def draws(seed, *, complete=False):
    """Use the existing pilot order by default. Complete gives the full indexed bank."""
    if seed not in SEEDS:
        raise ValueError("Unknown seed")
    practice = tables()["practice"]
    cases = training({"practice": practice}, False, OMIT)
    if len(cases) != 2304 or digest([r.inputs() for r in cases]) != PRACTICE:
        raise ValueError("Unrecognized practice bank")
    views = {}
    for i, pair in enumerate(practice):
        rng = Random(f"reader-averaging-v1/{seed}/{i}")
        while True:
            mapping = rng.sample(KEYS, len(KEYS))
            if all(i != j for i, j in enumerate(mapping)):
                break
        views[pair[0]] = (*variants(pair, mapping), mapping)
    data = []
    selected = cases if complete else Random(seed).sample(cases, STEPS * WIDTH)
    for item in selected:
        shuffled, renamed, mapping = views[item.table]
        second = Request(shuffled, item.key, item.ops)
        third = Request(renamed, mapping[item.key], item.ops)
        answer = solve(functions(item.table), item.key, item.ops)
        if (item.ops == OMIT or item.answer() != answer or second.answer() != answer
                or third.answer() != PAYLOAD + mapping[answer-PAYLOAD]
                or item.trace() != third.trace()):
            raise ValueError("View or oracle mismatch")
        data.append((item, second, third))
    return tuple(zip(*data, strict=True))
