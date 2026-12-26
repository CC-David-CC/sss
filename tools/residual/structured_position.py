"""Bind selective placement forks to the already measured full-shuffle histories."""

import argparse
import json
from pathlib import Path

from sss.records import file_sha256
from .structured_rebinding import (
    BRANCHES, TIMES, audit, count_checks, intervals, observations, paired, parents, reduce_one,
    require, validate_arm, validate_effects,
)

ARMS = ("move", "distractors", "stationary", "fixed")
PAIRS = (("move", "distractors"), ("order", "stationary"), ("order", "fixed"))
FIELDS = ("rows", "support", "answer", "both", "codes")
PLACED = tuple(f"placed_{j}" for j in range(24))


def schedule(n):
    require(n in (2, 4, 6, 8), "Need paired histories")
    return [(b, a) for i, a in enumerate(ARMS[:n//2]) for b in BRANCHES[::1 if i % 2 == 0 else -1]]


def placement(m, arm):
    require(arm in ARMS and set(m) == {*FIELDS, *PLACED, "partner_answer"}
            and all(type(v) is int and v >= 0 for v in m.values()), "Invalid count")
    n = 49152
    subset = {k: m[k] for k in FIELDS}
    count_checks(dict(unchanged=subset), "order")
    require(sum(m[k] for k in PLACED) == n and m["partner_answer"] <= n
            and m["both"] == m["support"], "Bad support or answer")
    if arm in ("distractors", "stationary"):
        require(m["support"] == n and all(m[k] == n//24 for k in PLACED), "Moved the support")
    if arm == "move":
        require(m["support"] == 0, "Support stayed in place")
    if arm in ("move", "distractors"):
        require(m["rows"] == n*22, "Wrong swap size")
    if arm == "fixed":
        require(all(v % 64 == 0 for v in m.values()), "Changing fixed layout")
    return subset


def check(data, base, pin, refs):
    original = audit(base, refs)
    require(len(base["runs"]) == 8 and data["factorial"] == pin and set(data["effects"]) == set(BRANCHES),
            "Need the complete reference")
    runs = {b: dict(order=original[b]["order"]) for b in BRANCHES}
    counts = {}
    for (b, a), r in zip(schedule(len(data["runs"])), data["runs"], strict=True):
        rows = []
        for row in r["rows"]:
            m = row["unchanged"]
            require(counts.setdefault((a, 0 if a == "fixed" else row["step"]), m) == m,
                    "Unmatched transformations")
            rows.append(dict(row, unchanged=placement(m, a)))
        validate_arm(dict(r, rows=rows), b, a, *refs[b])
        if a == "fixed":
            require(r["split"] == original[b]["order"]["split"], "Changed first epoch")
        runs[b][a] = r
    for b, current in runs.items():
        effects = data["effects"][b]
        require(set(effects) == {a+"-"+c for a, c in PAIRS if c in current}, "Missing change")
        for times in effects.values():
            require(set(times) == {"end", *(str(t) for t in TIMES)}, "Missing cutoff")
        validate_effects(current, effects)
    return runs


def contrasts(raw):
    results = {}
    for a, b in PAIRS:
        if b not in raw:
            continue
        effects = {}
        for t in (None, *TIMES):
            x, y = [observations(raw[k], t) for k in (a, b)]
            effects[str(t or "end")] = intervals(paired(*x), paired(*y)) if x and y else None
        results[f"{a}-{b}"] = effects
    return results


def main():
    p = argparse.ArgumentParser()
    p.add_argument("factorial", type=Path)
    p.add_argument("path", type=Path)
    p.add_argument("--source", type=Path)
    p.add_argument("--earlier", type=Path)
    p.add_argument("--original", type=Path)
    p.add_argument("--count", type=int, default=8)
    a = p.parse_args()
    base, pin, refs = json.loads(a.factorial.read_bytes()), file_sha256(a.factorial), parents()
    if a.source or a.earlier or a.original:
        if not (a.source and a.earlier and a.original):
            p.error("Expected all three input directories")
        data, raw = dict(factorial=pin, runs=[], effects={}), {b: {} for b in BRANCHES}
        reference = audit(base, refs)
        for b in BRANCHES:
            order, raw[b]["order"] = reduce_one(a.original, a.earlier, b, "order", refs[b][0])
            require(order == reference[b]["order"], "Changed order reference")
        for b, arm in schedule(a.count):
            run, raw[b][arm] = reduce_one(a.source, a.earlier, b, arm, refs[b][0])
            data["runs"].append(run)
        data["effects"] = {b: contrasts(rows) for b, rows in raw.items()}
        check(data, base, pin, refs)
        with a.path.open("x") as f:
            print(json.dumps(data, allow_nan=False, separators=(",", ":")), file=f)
    result = json.loads(a.path.read_bytes())
    check(result, base, pin, refs)
    print(file_sha256(a.path))
    print(result["effects"])


if __name__ == "__main__":
    main()
