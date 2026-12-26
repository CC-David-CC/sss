"""Reproduce a withheld routing combination using verified fresh reader caches."""

import argparse
from itertools import product
import json
from math import isfinite
from pathlib import Path
from time import perf_counter

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_chain import reference
from sss.suites.ascii_school.reader_command_graph import PAIRS_TO_RUN, evaluate, targets
from sss.suites.ascii_school.reader_commands import ARMS, FOILS, SEEDS, STEPS, assess, fixed, pack
from sss.suites.ascii_school.reader_fanout import N, VIEWS, inputs, interval, requests
from sss.suites.ascii_school.reader_fanout_fresh import panel
from sss.suites.ascii_school.reader_relay import items
from .audit_structured_replication import require
from .reader_fanout_fresh import FIRST, audit as fresh, source

BASE = FIRST.with_name("fresh-fanout.json")
FIXED = {kind: digest(fixed(kind)) for kind in ("solver", *FOILS)}


def reduce(root, path):
    start = perf_counter()
    previous = json.loads(BASE.read_bytes())
    fresh(previous)
    bank = items(panel())
    cases = list(requests(bank))
    truth = reference(bank)
    gold = targets(cases, truth)
    caches = {}
    for ref in previous["readers"]:
        name = ref["name"]
        record, caches[name] = source(root, name, bank)
        require(record == ref, "Changed source")
    policies = {pin: pack(fixed(kind)) for kind, pin in FIXED.items()}
    runs = []
    for line in path.read_bytes().splitlines():
        run = json.loads(line)
        rows = run.pop("private_table")
        pin = digest(rows)
        require(pin == run["rows"][-1]["decisions"] and all(
            run["rows"][-1][k] == v for k, v in assess(rows).items()), "Changed final decisions")
        policies[pin] = pack(rows)
        runs.append(run)
    planned = {k: inputs(cases, cache) for k, cache in caches.items()}
    prepared = perf_counter()
    ideal = evaluate(inputs(cases, truth), truth, policies[FIXED["solver"]], gold)
    results = {}
    for pin, policy in policies.items():
        results[pin] = [evaluate(planned[a], caches[b], policy, gold) for a, b in PAIRS_TO_RUN]
    return dict(parent=file_sha256(BASE), runs=runs, fixed=FIXED, ideal=ideal,
                pairs=PAIRS_TO_RUN, results=results, setup_s=prepared-start, eval_s=perf_counter()-prepared)


def check_result(result, wiring=None):
    scores = result["commands"]
    require(set(scores) == {"00", "01", "10", "11"}, "Missing command")
    for record in [result, *scores.values()]:
        counts = record["quartets"]
        require(len(counts) == 12 and all(type(x) is int and 0 <= x <= 576 for x in counts)
                and sum(counts) == record["strict"], "Bad quartets")
    for i, n in enumerate(result["quartets"]):
        values = [record["quartets"][i] for record in scores.values()]
        require(sum(values)-3*576 <= n <= min(values), "Impossible intersection")
    for label, r in scores.items():
        cmd = label if wiring is None else wiring[label]
        u, d, c = (r[k] for k in ("upstream", "downstream", "complete"))
        require(0 <= u <= N and 0 <= d <= N and max(0, u+d-N) <= c <= min(u, d)
                and 0 <= r["strict"] <= c and r["strict"] <= r["all_outputs"] <= d
                and set(r["edits"]) == set(VIEWS[1:]), "Wrong task counts")
        for k, pair in r["edits"].items():
            require(len(pair) == 2, "Incomplete pair")
            for j, edit in enumerate(pair):
                causal = k == VIEWS[j+1] or k == VIEWS[2-j] and cmd[j] == "1"
                valid = N-edit["invalid"]
                wrong = valid-edit["flips"] if causal else edit["flips"]
                require(0 <= edit["flips"] <= valid <= N and edit["wrong_change"] == wrong
                        and r["all_outputs"] <= edit["both"] <= valid-wrong, "Bad causal counts")


def audit(data):
    grid = fresh(json.loads(BASE.read_bytes()))
    require(file_sha256(BASE) == data["parent"] and data["fixed"] == FIXED
            and tuple(map(tuple, data["pairs"])) == PAIRS_TO_RUN
            and 0 < data["eval_s"] < 3600 and data["setup_s"] > 0, "Wrong parent or budget")
    check_result(data["ideal"])
    require(data["ideal"]["strict"] == N, "Failed solver")
    arms, starts = {}, {}
    for (seed, arm), run in zip(product(SEEDS, ARMS), data["runs"], strict=True):
        require((run["seed"], run["arm"]) == (seed, arm) and run["torch"] == data["runs"][0]["torch"]
                and run["labels_equal"] == (576 if arm == "shift" else 864)
                and 0 < run["train_s"] <= run["total_s"], "Unmatched training")
        for step, row in zip(STEPS, run["rows"], strict=True):
            require(row["step"] == step and 0 <= row["correct"] <= 864
                    and isfinite(row["loss"]) and row["loss"] >= 0 and 0 < row["elapsed"] <= run["train_s"]
                    and all(len(bytes.fromhex(row[k])) == 32 for k in ("model", "decisions")), "Bad reading")
            if not step:
                require(starts.setdefault(seed, row["model"]) == row["model"], "Unmatched init")
            for split, n in (("practice", 432), ("withheld", 144)):
                s = row[split]
                a, b = s["wrong"]
                require(0 <= min(a, b) <= max(a, b) <= n and max(0, n-a-b) <= s["both"] <= n-max(a, b),
                        "Impossible decisions")
            require(len(row["edits"]) == 2, "Missing role")
            for role in row["edits"]:
                for label, n in (("other", 288), ("active", 144), ("unchanged", 144)):
                    e = role[label]
                    wrong = n-e["flips"] if label == "active" else e["flips"]
                    require(e["n"] == n and 0 <= wrong <= n and e["wrong_change"] == wrong
                            and 0 <= e["both"] <= n-wrong, "Wrong command edit")
        arms[seed, arm] = run["rows"][-1]["decisions"]
    require(len(set(starts.values())) == 3 and sum(r["total_s"] for r in data["runs"]) <= 300,
            "Wrong seeds or time")
    values = data["results"]
    require(set(values) == set(FIXED.values()) | set(arms.values()), "Missing control")
    for pin, cells in values.items():
        for pair, r in zip(PAIRS_TO_RUN, cells, strict=True):
            check_result(r)
            if pin == FIXED["solver"]:
                for command, wire in (("00", "independent"), ("11", "overlap")):
                    require(r["commands"][command] == grid[pair][wire][wire], "Changed reference")
    return arms


def compare(data):
    arms = audit(data)
    values = data["results"]
    for seed in SEEDS:
        local = values[arms[seed, "local"]]
        joint = values[arms[seed, "joint"]]
        negatives = [values[arms[seed, arm]] for arm in ("blind", "shift")]
        negatives.extend(values[FIXED[k]] for k in FOILS)
        bad = max(r["strict"] for r in local[4:])
        summary = []
        for i, (left, right) in enumerate(zip(local[:4], joint[:4], strict=True)):
            gap = interval(left["quartets"], right["quartets"])
            high = max(bad, *(control[i]["strict"] for control in negatives))
            ok = left["strict"]*10 >= 9*N and (left["strict"]-high)*20 >= N
            summary.append(dict(local=left["strict"], joint=right["strict"], high=high,
                                gap=gap, practical=ok, advantage=gap["low"] > 0 and gap["delta"]*20 >= N))
        yield seed, summary


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--cache", type=Path)
    p.add_argument("--controllers", type=Path)
    a = p.parse_args()
    if a.cache or a.controllers:
        if not (a.cache and a.controllers):
            p.error("Supply both inputs")
        data = reduce(a.cache, a.controllers)
        audit(data)
        with a.path.open("x") as f:
            print(json.dumps(data, allow_nan=False, separators=(",", ":")), file=f)
    data = json.loads(a.path.read_bytes())
    print(file_sha256(a.path), data["setup_s"], data["eval_s"])
    for seed, rows in compare(data):
        print(seed, rows)
    for pin, cells in data["results"].items():
        print(pin[:10], [(r["strict"], r["commands"]["11"]["strict"]) for r in cells])


if __name__ == "__main__":
    main()
