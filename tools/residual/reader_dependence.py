"""Score command mask discovery, reversals, frozen interventions and ambiguous tasks."""

import argparse
from itertools import product
import json
from pathlib import Path
from time import perf_counter

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_chain import reference
from sss.suites.ascii_school.reader_command_graph import PAIRS_TO_RUN, evaluate, targets as tasks
from sss.suites.ascii_school.reader_commands import EXAMPLES, MODES, SEEDS, STEPS, fixed, pack
from sss.suites.ascii_school.reader_dependence import TASKS, edits, enabled, masks, targets
from sss.suites.ascii_school.reader_fanout import N, inputs, interval, requests
from sss.suites.ascii_school.reader_fanout_fresh import panel
from sss.suites.ascii_school.reader_relay import items
from .audit_structured_replication import require
from .reader_commands import BASE, FIXED, audit as prior, check_result, source

PARENT = BASE.with_name("commands1.json")
ARMS = ("joint", "patch", "wrong", "closed", "own", "other", "discovered", "swapped", "blind", "shift")


def policies(task):
    ideal = targets(task, EXAMPLES)
    return dict(ideal=ideal, inverted=[(1-a, 1-b) for a, b in ideal],
                always=fixed("always"), never=fixed("never"))


def mapping(task):
    return {"".join(map(str, c)): "".join(map(str, enabled(task, c))) for c in MODES}


def reduce(cache, fitted):
    start = perf_counter()
    parent = json.loads(PARENT.read_bytes())
    prior(parent)
    data = json.loads(fitted.read_bytes())
    private = data.pop("private_tables")
    bank = items(panel())
    cases = list(requests(bank))
    truth = reference(bank)
    gold = tasks(cases, truth)
    readers = {}
    for ref in json.loads(BASE.read_bytes())["readers"]:
        meta, readers[ref["name"]] = source(cache, ref["name"], bank)
        require(meta == ref, "Cache metadata changed")
    sources = {k: inputs(cases, r) for k, r in readers.items()}
    prepared = perf_counter()
    grid = {}
    for task in TASKS:
        table = {digest(v): v for v in policies(task).values()}
        for run in data["runs"]:
            if run["task"] != task:
                continue
            row = run["rows"][-1]
            pin = row["decisions"]
            values = private[pin]
            require(digest(values) == pin and edits(task, values) == row["edits"], "Wrong controller")
            matches = [tuple(x) == y for x, y in zip(values, targets(task, EXAMPLES), strict=True)]
            require(sum(matches[:432]) == row["practice"] and sum(matches[432:]) == row["withheld"],
                    "Bad symbolic counts")
            table[pin] = values
        goal = {c: gold[enabled(task, c)] for c in MODES}
        grid[task] = {pin: [evaluate(sources[a], readers[b], pack(v), goal) for a, b in PAIRS_TO_RUN]
                      for pin, v in table.items()}
    return dict(data, parent=file_sha256(PARENT), pairs=PAIRS_TO_RUN, grid=grid,
                prepare_s=prepared-start, score_s=perf_counter()-prepared)


def audit(data):
    parent = json.loads(PARENT.read_bytes())
    prior(parent)
    require(data["parent"] == file_sha256(PARENT) and data["torch"] == parent["runs"][0]["torch"]
            and tuple(map(tuple, data["pairs"])) == PAIRS_TO_RUN and 0 < data["total_s"] <= 600
            and 0 < data["score_s"] <= 3600 and data["prepare_s"] > 0, "Unmatched context")
    require(set(data["grid"]) == set(data["plans"]) == set(TASKS), "Missing task")
    previous = {(r["seed"], "own" if r["arm"] == "local" else r["arm"]): r for r in parent["runs"]}
    runs = {}
    for key, run in zip(product(SEEDS, TASKS, ARMS), data["runs"], strict=True):
        seed, task, arm = key
        require(tuple(run[k] for k in ("seed", "task", "arm")) == key, "Missing arm")
        runs[key] = run
        patch = arm in ("patch", "wrong", "closed")
        last = run["rows"][-1]
        if patch:
            base = runs[seed, task, "joint"]
            require(run["key"] == base["key"] and base["rows"][-1]["model"] == last["model"],
                    "Not a frozen intervention")
        if task == "own" and (seed, arm) in previous:
            for a, b in zip(run["rows"], previous[seed, arm]["rows"], strict=True):
                require(all(a[n] == b[n] for n in ("model", "decisions", "loss", "step"))
                        and a["fit"] == b["correct"], "Failed original replay")
        if task == "different":
            ref = runs[seed, "either", arm]
            require(run["key"] == ref["key"] and all(
                a[k] == b[k] for a, b in zip(run["rows"], ref["rows"], strict=True)
                for k in ("step", "practice", "model", "decisions")), "Distinguishable practice")
        for step, row in zip((STEPS[-1],) if patch else STEPS, run["rows"], strict=True):
            require(step == row["step"] and 0 <= row["practice"] <= 432 and 0 <= row["withheld"] <= 144
                    and all(len(bytes.fromhex(row[k])) == 32 for k in ("decisions", "model"))
                    and (patch or 0 <= row["fit"] <= 864 and 0 <= row["loss"] < float("inf")),
                    "Bad measurement")
        reference_edits = edits(task, targets(task, EXAMPLES))
        for role, conditions in reference_edits.items():
            for case, gold in conditions.items():
                z = last["edits"][role][case]
                n = gold["n"]
                wrong = n-z["flips"] if case == "relevant" else z["flips"]
                require(z["n"] == n and 0 <= wrong <= n and z["wrong_change"] == wrong
                        and 0 <= z["both"] <= n-wrong, "Bad edit census")
    times = data["timings"]
    require(set(times) == {r["key"] for r in runs.values()} and min(times.values()) > 0
            and sum(times.values()) <= data["total_s"], "Unaccounted fit")
    ideal = parent["results"][FIXED["solver"]]
    for task in TASKS:
        counts, keep = masks(task)
        plan = data["plans"][task]
        require(plan["discovery_s"] > 0 and digest([counts, keep]) == digest([plan["counts"], plan["masks"]]),
                "Changed practice evidence")
        grid = data["grid"][task]
        need = {r["rows"][-1]["decisions"] for r in runs.values() if r["task"] == task}
        require(set(grid) == need | {digest(v) for v in policies(task).values()}, "Missing graph")
        wiring = mapping(task)
        for pin, values in grid.items():
            for r, ref in zip(values, ideal, strict=True):
                check_result(r, wiring)
                if pin == digest(policies(task)["ideal"]):
                    require(all(r["commands"][k] == ref["commands"][v] for k, v in wiring.items()),
                            "Incorrect reference wiring")
                if task == "own" and pin in parent["results"]:
                    require(values == parent["results"][pin], "Changed reader replay")
        for seed in SEEDS:
            for arm in ("discovered", "swapped"):
                same = next(k for k in ("joint", "own", "other") if keep[k] == keep[arm])
                a, b = [runs[seed, task, k] for k in (same, arm)]
                require(a["key"] == b["key"] and a["rows"] == b["rows"], "Mask replay changed")
    return runs


def compare(data):
    runs = audit(data)
    for seed, task in product(SEEDS, TASKS):
        values = data["grid"][task]
        by_arm = {a: values[runs[seed, task, a]["rows"][-1]["decisions"]] for a in ARMS}
        good = by_arm["discovered"]
        print(seed, task, {a: (runs[seed, task, a]["rows"][-1]["withheld"],
                               *[s["strict"] for s in by_arm[a][:2]]) for a in ARMS})
        if task not in ("own", "other"):
            continue
        effects = []
        for i, left in enumerate(good[:4]):
            high = max(good[4]["strict"], good[5]["strict"],
                       *(by_arm[k][i]["strict"] for k in ("swapped", "blind", "shift")))
            gap = interval(left["quartets"], by_arm["swapped"][i]["quartets"])
            effects.append((left["strict"], high, gap["low"], gap["high"]))
        print(effects)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--cache", type=Path)
    p.add_argument("--fits", type=Path)
    a = p.parse_args()
    if a.cache or a.fits:
        if not (a.cache and a.fits):
            p.error("Need private controller and reader responses")
        data = reduce(a.cache, a.fits)
        audit(data)
        with a.path.open("x") as f:
            print(json.dumps(data, separators=(",", ":"), allow_nan=False), file=f)
    data = json.loads(a.path.read_bytes())
    print(file_sha256(a.path), data["total_s"], data["prepare_s"], data["score_s"])
    compare(data)


if __name__ == "__main__":
    main()
