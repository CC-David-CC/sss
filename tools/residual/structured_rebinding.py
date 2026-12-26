"""Audit the factorial practice forks without exporting masks or trajectories of individual tables."""

import argparse
import json
from math import isfinite
from pathlib import Path
from random import Random

from sss.records import file_sha256
from .audit_structured_delayed import compact, comparable, milestones, read, require
from .structured_continuation import PRIOR, chain, history, next_steps, paired, present, validate

BASE = 294912
END = 344064
PAIR = "401ac67bd376a750a0f1a748c490840b9c24cfd7e28ac652c61280f8dc6a4fec"
PARENT = "67695eae7b003f215f9671de9dc5402d19e165e838465ba92b2db87d8a47e677"
BRANCHES = ("continue", "full_ft")
ARMS = ("replay", "order", "binding", "joint")
TIMES = (300, 600, 900)
EXTRAS = ("transformed", "prep_s", "unchanged")


def schedule(count):
    require(count in (2, 4, 6, 8), "Need complete history pairs")
    return [(branch, arm) for i, arm in enumerate(ARMS[:count//2])
            for branch in BRANCHES[::1 if i % 2 == 0 else -1]]


def parents():
    paths = [PRIOR.with_name(f"pair{s}.json") for s in range(147456, END+1, 49152)]
    earlier, pin = chain(paths[:-1])
    require(pin == PARENT and file_sha256(paths[-1]) == PAIR, "Different parent or reference")
    refs = json.loads(paths[-1].read_bytes())["runs"]
    for parent, ref in zip(earlier, refs, strict=True):
        validate(ref, parent, refs[0]["order"], pin, next_steps(BASE))
    return {a["branch"]: (a, b) for a, b in zip(earlier, refs, strict=True)}


def count_checks(row, arm):
    n = 49152
    m = row["unchanged"]
    require(set(m) == {"rows", "codes", "answer", "support", "both"}
            and all(type(v) is int and v >= 0 for v in m.values())
            and m["support"] <= min(n, m["rows"]) and m["answer"] <= min(n, m["codes"])
            and m["rows"] <= 24*n and m["codes"] <= 12*n
            and max(0, m["support"]+m["answer"]-n) <= m["both"] <= min(m["support"], m["answer"]),
            "Contradictory collision counts")
    if arm in ("replay", "binding"):
        require((m["rows"], m["support"]) == (24*n, n), "Unexpected movement")
    if arm in ("replay", "order"):
        require((m["codes"], m["answer"]) == (12*n, n), "Unexpected recoding")


def validate_arm(run, branch, arm, parent, reference):
    require((run["branch"], run["intervention"], run["reference"]) == (branch, arm, PAIR), "Wrong arm")
    validate(run, parent, reference["order"], PARENT, next_steps(BASE))
    last = 0.
    for row, ref in zip(run["rows"], reference["rows"], strict=True):
        count_checks(row, arm)
        require(0 <= row["transformed"] <= 768 and last < row["prep_s"] <= row["elapsed"]-row["train_s"],
                "Bad transformed fit or timing")
        last = row["prep_s"]
        if arm == "replay":
            require(row["transformed"] == row["fit"] and comparable(ref) == comparable({
                k: v for k, v in row.items() if k not in EXTRAS}), "Lost original trajectory")
    require(run["rows"][-1]["elapsed"] <= 1800, "Over budget")


def reduce_one(source, earlier, branch, arm, parent):
    path = source/"results"/f"{branch}-{arm}.jsonl"
    header, raw = read(path)
    old = history(earlier/"results"/f"{branch}.jsonl", parent)
    receipt = json.loads(path.with_suffix(".receipt.json").read_bytes())
    pin, size, seconds = (source/f"{branch}-{arm}.archive").read_text().split()
    require(pin == receipt["sha256"] and int(size) == receipt["size"], "Unverified endpoint")
    rows = []
    for row in raw:
        for name in ("groups", "correct"):
            present(row, name)
        rows.append(dict(compact(row, old), **{k: row[k] for k in EXTRAS}))
        old = row
    return dict(header, rows=rows, receipt=dict(receipt, archive_s=float(seconds)),
                milestones=milestones(parent["rows"]+rows)), raw


def intervals(left, right):
    require(len(left) == len(right) == 48 and set(left+right) <= {0, 1}, "Wrong family outcomes")
    diff = [a-b for a, b in zip(left, right, strict=True)]
    rng = Random(7630)
    draws = sorted(sum(rng.choices(diff, k=48)) for _ in range(2000))
    return dict(delta=sum(diff), gained=diff.count(1), lost=diff.count(-1), low=draws[49], high=draws[1949])


def observations(rows, time):
    done = [r for r in rows if time is None or r["elapsed"] <= time]
    return done[-2:] if len(done) >= 2 else []


def comparisons(rows):
    results = {}
    for a, b in (("order", "replay"), ("binding", "replay"), ("joint", "replay"),
                 ("joint", "order"), ("joint", "binding")):
        if a not in rows:
            continue
        effects = {}
        for time in (None, *TIMES):
            left, right = [observations(rows[k], time) for k in (a, b)]
            effects[str(time or "end")] = (intervals(paired(*left), paired(*right)) if left and right else None)
        results[f"{a}-{b}"] = effects
    return results


def validate_effects(runs, effects):
    for name, values in effects.items():
        a, b = name.split("-")
        for time in (None, *TIMES):
            left, right = [observations(runs[k]["rows"], time) for k in (a, b)]
            item = values[str(time or "end")]
            if not (left and right):
                require(item is None, "Missing time should be explicit")
                continue
            x, y = [p[-1]["groups_change"]["retained"] for p in (left, right)]
            gained, lost = item["gained"], item["lost"]
            require(item["delta"] == x-y == gained-lost and 0 <= gained <= x and 0 <= lost <= y
                    and x+lost <= 48 and -48 <= item["low"] <= item["high"] <= 48,
                    "Bad paired interval")


def audit(data, refs):
    require(set(data["effects"]) == set(BRANCHES), "Missing history")
    runs = {k: {} for k in BRANCHES}
    draws = {}
    for (branch, arm), run in zip(schedule(len(data["runs"])), data["runs"], strict=True):
        validate_arm(run, branch, arm, *refs[branch])
        runs[branch][arm] = run
        for row in run["rows"]:
            for k, n in row["unchanged"].items():
                factor = arm if k == "both" else (
                    arm in ("binding", "joint") if k in ("answer", "codes") else arm in ("order", "joint"))
                require(draws.setdefault((factor, k, row["step"]), n) == n, "Unmatched practice transforms")
    for branch, run in runs.items():
        effects = data["effects"][branch]
        expected = {f"{a}-{b}" for a in run if a != "replay"
                    for b in (("replay", "order", "binding") if a == "joint" else ("replay",))}
        require(set(effects) == expected, "Missing comparison")
        validate_effects(run, effects)
    return runs


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--source", type=Path)
    p.add_argument("--earlier", type=Path)
    p.add_argument("--count", type=int, default=8)
    a = p.parse_args()
    refs = parents()
    if a.source or a.earlier:
        if not (a.source and a.earlier):
            p.error("Need both private sources")
        raw, records = {b: {} for b in BRANCHES}, []
        for branch, arm in schedule(a.count):
            header, rows = reduce_one(a.source, a.earlier, branch, arm, refs[branch][0])
            records.append(header)
            raw[branch][arm] = rows
        data = dict(runs=records, effects={b: comparisons(r) for b, r in raw.items()})
        audit(data, refs)
        with a.path.open("x") as f:
            print(json.dumps(data, allow_nan=False, separators=(",", ":")), file=f)
    data = json.loads(a.path.read_bytes())
    runs = audit(data, refs)
    print(file_sha256(a.path))
    for branch, current in runs.items():
        for arm, run in current.items():
            rows = run["rows"]
            print(branch, arm, [(r["fit"], r["transformed"], r["exact"], r["groups"]) for r in rows],
                  rows[-1]["groups_change"], round(rows[-1]["elapsed"], 3))
        print(data["effects"][branch])


if __name__ == "__main__":
    main()
