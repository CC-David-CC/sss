"""Independent development queries for partial renewal of a packet key/value cache."""

from collections import Counter

from .reader_address import topology
from .reader_budget import candidates, check_stream, source_keys
from .reader_compensation import excluded, panel as compensation
from .reader_coordination import panels as coordinated
from .reader_crossing import family
from .reader_erasure import build as erasure
from .reader_fanout_fresh import panel as fanout
from .reader_relay import fresh as relay
from .structured_teaching import graph_at, variants

START = 264000
SIZE = 48


def generate(reserved):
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
            raise ValueError("No unused table")
    for field, n in ((lambda e: e.value, 12), (lambda e: e.support(), 24), (lambda e: e.query[1], 2)):
        counts = Counter(field(g["original"]) for g in groups)
        if len(counts) != n or set(counts.values()) != {SIZE//n}:
            raise ValueError("Unbalanced queries")
    return groups


def panel(stream):
    practice = source_keys(stream)
    seen = excluded() | practice
    for groups in (compensation(), relay(), fanout(), *candidates(practice).values(), erasure(practice),
                   coordinated(stream)["validation"]):
        seen.update(topology(x.rows) for g in groups for x in g.values())
    data = generate(seen)
    check_stream({"cache": data}, stream)
    return data


def cases(groups):
    if len(groups) != SIZE:
        raise ValueError("Incomplete development panel")
    return [e for i, group in enumerate(groups, START) for e in family(group, i)]
