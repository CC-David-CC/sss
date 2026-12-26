"""Shared fresh families for structured selection, full graphs and easy copies."""

from dataclasses import asdict

from sss.records import digest
from .structured_selection import restrict
from .structured_teaching import copy_group, panels

SEEDS = (7311, 7312, 7313)
SIZES = (1, 4, 24)


def fingerprint(groups):
    return digest([{k: asdict(v) for k, v in g.items()} for g in groups])


def views(groups):
    return {1: [copy_group(g["original"]) for g in groups], 4: restrict({"validation": groups})["validation"],
            24: groups}


def development():
    base = panels(extra=7*768)
    practice = base["practice"]
    inputs = {1: [copy_group(g["original"])["original"] for g in practice[:768]],
              4: [g["original"] for g in restrict({"practice": practice})["practice"]],
              24: [g["original"] for g in practice]}
    return inputs, views(base["validation"])


def bindings(group):
    return {tuple(sorted(row[:3] for row in e.rows)) for e in group.values()}


def choose(candidates, excluded, blocks=4):
    if len(candidates) % 24 or blocks < 1:
        raise ValueError("Expected complete blocks")
    seen, selected = set(excluded), []
    for start in range(0, len(candidates), 24):
        fresh = set()
        for g in candidates[start:start+24]:
            keys = bindings(g)
            if not keys.isdisjoint(seen) or not keys.isdisjoint(fresh):
                break
            fresh.update(keys)
        else:
            selected.extend(range(start, start+24))
            seen.update(fresh)
            if len(selected) == 24*blocks:
                return selected
    raise ValueError("Insufficient disjoint blocks")


def assessment():
    # Placement draws and family checks must include all earlier examples.
    base = panels(extra=7*768, heldout=768)
    reduced = restrict(base)
    excluded = {key for split in ("practice", "validation") for g in reduced[split] for key in bindings(g)}
    indices = choose(reduced["heldout"], excluded)
    full = [base["heldout"][i] for i in indices]
    return {1: [copy_group(g["original"]) for g in full],
            4: [reduced["heldout"][i] for i in indices], 24: full}
