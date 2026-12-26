"""Sixteen changes to a fixed table, crossing history with row order and payload."""

from collections import Counter
from random import Random

from .reader_address import topology
from .reader_budget import candidates, check_stream, source_keys
from .reader_cache import cases, generate
from .reader_compensation import excluded, panel as compensation
from .reader_coordination import panels as coordinated
from .reader_crossing import codebook
from .reader_erasure import build as erasure
from .reader_fanout_fresh import panel as fanout
from .reader_relay import fresh as relay
from .structured_replication import fingerprint
from .structured_teaching import Example, PAYLOAD, graph_at, variants
from ...records import digest

START = 266016
SIZE = 48
PRIOR = ("71e7b6951b4ef829d5a93d31c0f6068f75ddd8b766eac815d10ef067a947af52",
         "2be0ccbd5a0819be4a713183e793ece4a520d64c6ccc274f5c15b7559a4f8324")


def generate_tables(reserved):
    seen = set(reserved)
    groups = []
    for i in range(START, START+SIZE):
        for attempt in range(100):
            try:
                group = variants(*graph_at("validation", i, attempt), i)
            except ValueError as e:
                if str(e) != "No degree-preserving swap":
                    raise
                continue
            edits = {topology(x.rows) for x in group.values()}
            if edits.isdisjoint(seen):
                seen.update(edits)
                groups.append(group)
                break
        else:
            raise ValueError("No disjoint table")
    for field, size in ((lambda e: e.value, 12), (lambda e: e.support(), 24), (lambda e: e.query[1], 2)):
        counts = Counter(field(g["original"]) for g in groups)
        if len(counts) != size or set(counts.values()) != {SIZE//size}:
            raise ValueError("Unbalanced requests")
    return groups


def panel(stream):
    practice = source_keys(stream)
    seen = excluded() | practice
    for groups in (compensation(), relay(), fanout(), *candidates(practice).values(), erasure(practice),
                   coordinated(stream)["validation"]):
        seen.update(topology(x.rows) for g in groups for x in g.values())
    prior = generate(seen)
    if (fingerprint(prior), digest([e.tokens() for e in cases(prior)])) != PRIOR:
        raise ValueError("Wrong cache exclusion")
    seen.update(topology(x.rows) for g in prior for x in g.values())
    groups = generate_tables(seen)
    check_stream({"history": groups}, stream)
    return groups


def histories(group, index):
    """Same last two requests after different earlier permutations."""
    base = group["original"]
    orders = [[base.query], [base.query]]
    used = {group[k].query for k in ("original", "key", "relation")}
    rng = Random(f"reader-history/{index}")
    for j in range(4):
        end = group[("key", "relation")[(j+index) % 2]]
        choices = sorted(row[:2] for row in base.rows if row[1] == end.query[1]
                         and row[:2] not in used and row[3] not in (base.value, end.value))
        x, y = rng.sample(choices, 2)
        used.update((x, y))
        orders[0].extend((x, y, end.query, base.query))
        orders[1].extend((y, x, end.query, base.query))
    return orders


def episode(group, index):
    orders = histories(group, index)
    code = codebook(index)
    lanes = []
    for name in ("original", "order"):
        rows = group[name].rows
        altered = tuple((s, r, d, code[v-PAYLOAD]) for s, r, d, v in rows)
        for table in (rows, altered):
            for queries in orders:
                lane = []
                for query in queries:
                    value, = [row[-1] for row in table if row[:2] == query]
                    if lane and lane[-1].value == value:
                        raise ValueError("Unchanged answer")
                    lane.append(Example(query, table, value))
                lanes.append(lane)
    return tuple(zip(*lanes, strict=True))


def episodes(groups):
    if len(groups) != SIZE:
        raise ValueError("Wrong panel size")
    return [episode(group, i) for i, group in enumerate(groups, START)]


def inputs(groups):
    return fingerprint(groups), digest([e.tokens() for ep in episodes(groups) for step in ep for e in step])
