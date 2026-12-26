"""Matched rerun schedules for two tables across edits, codebooks and orderings."""

from collections import Counter
from math import isfinite
from random import Random

from .reader_address import topology
from .reader_budget import allocations, candidates, check_stream, select, source_keys
from .reader_compensation import excluded, panel as compensation
from .reader_crossing import family
from .reader_erasure import build as erasure
from .reader_fanout_fresh import panel as fanout
from .reader_relay import fresh as relay
from .structured_teaching import graph_at, variants

START = 262008
SIZE = 96


def panels(stream):
    keys = source_keys(stream)
    prior = candidates(keys)
    reserved = excluded() | keys
    for groups in (compensation(), relay(), fanout(), *prior.values(), erasure(keys)):
        reserved.update(topology(x.rows) for g in groups for x in g.values())
    result = []
    for i in range(START, START+SIZE):
        for attempt in range(100):
            graph, code = graph_at("validation", i, attempt)
            try:
                group = variants(graph, code, i)
            except ValueError as e:
                if str(e) != "No degree-preserving swap":
                    raise
                continue
            edits = {topology(x.rows) for x in group.values()}
            if edits.isdisjoint(reserved):
                result.append(group)
                reserved.update(edits)
                break
        else:
            raise ValueError("No fresh graph")
    for field, n in ((lambda e: e.value, 12), (lambda e: e.support(), 24), (lambda e: e.query[1], 2)):
        counts = Counter(field(g["original"]) for g in result)
        if len(counts) != n or set(counts.values()) != {SIZE//n}:
            raise ValueError("Unbalanced questions")
    data = dict(practice=prior["practice"], validation=result)
    check_stream(data, stream)
    return data


def cases(groups):
    if len(groups) != SIZE:
        raise ValueError("Wrong panel size")
    return [x for i, g in enumerate(groups, START) for x in family(g, i)]


def pooled(scores, width):
    if width == 2:
        return [(x+scores[i ^ 4])/2 for i, x in enumerate(scores)]
    if width == 8:
        return [a for i in range(0, len(scores), 8) for a in [sum(scores[i:i+8])/8]*8]
    raise ValueError("Unknown grouping")


def policies(scores, request):
    n = len(scores)
    if not n or n % 32 or len(request) != n or not all(map(isfinite, (*scores, *request))):
        raise ValueError("Need complete finite table pairs")
    bundle = select(pooled(scores, 8))
    false = [i ^ 16 if i & 4 else i for i in range(n)]
    moved = select(pooled([scores[i] for i in false], 8))
    same_type = [bundle[i] or bundle[i ^ 16] for i in range(n)]
    relation = [(i//8) % 2 for i in range(n)]
    random = [0]*n
    rng = Random(7691)
    for group in allocations(n):
        random[rng.sample(sorted(group), 4)[0]] = 1
    return dict(local=select(scores), order=select(pooled(scores, 2)), bundle=bundle,
                opposite=[bundle[i ^ 16] for i in range(n)], random_table=select(same_type),
                false=[moved[i] for i in false], request=select(request), relation=select(relation),
                key=select([-x for x in relation]), random=random, wrong=bundle.copy())
