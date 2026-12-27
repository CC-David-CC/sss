"""Audit and export aggregate readings for the registered two-field experiment."""

import argparse
import csv
import json
import math
from collections import defaultdict
from io import StringIO
from pathlib import Path

from sss.records import digest

DATA = Path(__file__).resolve().parents[2] / "docs/residual/episodic-memory"
ORDER = (
    ("packet", "together"), ("sequence", "apart"),
    ("packet", "ordinary"), ("sequence", "ordinary"),
    ("packet", "apart"), ("sequence", "together"),
)
STEPS = (0, 8, 16, 32, 64, 128, 256, 384, 512, 768, 1024, 1536, 2048, 3072, 4096, 6144, 8192, 9216, 12288)
LIVE = (0, 32, 128, 512, 1536, 3072, 6144, 9216, 12288)
FULL = (0, 6144, 12288)
N = 32
PARENT = {
    "packet": "e3d1ef9d8593e4301909c3003653e55eb3fd581ea5aea66cfbeddbab8f09edeb",
    "sequence": "4f73bc2de3818682e1ae8fb6791ed7637a7eb0cd93a2a606e7a084dfad16debc",
}
STREAM = {
    "together": "79fcbf2a8818ab08301ab70350eeae3c96ca725dfe5250e83c9d4f71c07d47f8",
    "apart": "77b5948c449a010aea2d72d883873e0c5f33636210d4e504483c6b3b49d3052e",
    "ordinary": "b3ec48d591e29dc46080aa01aa85b133afa9ef6bd7af8424702af3d1da06739e",
}
OLD = "fcbec00a3c5e943ea5033fd0fa2da3bcf7dd7c417a5f2128988fec4f5debbd35"
PROBE = "3e9939f6735145ceda2eee11b5d7414abae9c653831d9a43de846fb2d1b3ba53"
RECIPE = "6eae547981cd40ff78c238769d069a1f99b36526aabfc6bc4c3aaae51e0703c2"
FAMILIES = {
    "follow_actor": 8, "follow_parent": 8, "grandparent": 8,
    "recover_actor_empty": 5, "recover_actor_nonempty": 3,
}
FREE = ("first", "calls", "correct", "exact")
SPLIT = ("strict", "text", "actor", "original", "swapped", "items")
COST = ("tokens", "labels", "positions")
PREFIX = ("path", "first", "calls", "answer")
CONDITIONS = ("given", "hidden_id", "hidden_field")
SECOND = ("field", "id", "call")
DETAIL = ("changed", "wording", "schema")
COUNTERS = ("n", *FREE, "invalid", "premature", "stopped", "queries", "extra", "tokens")


def require(condition, why):
    if not condition:
        raise ValueError(why)


def count(x, limit):
    require(type(x) is int and 0 <= x <= limit, f"Expected a count in [0, {limit}]")
    return x


def overlap(both, left, right, n=N):
    """Both must be the intersection of two subsets of one panel."""
    count(both, n)
    require(max(0, left + right - n) <= both <= min(left, right), "Impossible paired count")
    return both


def groups(g):
    """Each four-way group crosses two fields with two versions of one history."""
    require(g.keys() == {"n", *SPLIT} and count(g["n"], N) == N, "Four-way coverage")
    items = count(g["items"], 4 * N)
    for a, b in (("text", "actor"), ("original", "swapped")):
        x, y = count(g[a], N), count(g[b], N)
        overlap(g["strict"], x, y)
        require(2 * (x + y) <= items <= 2 * N + x + y, "Pair counts contradict items")
    return g["strict"]


def intersect(result, a, b):
    for item in SPLIT:
        overlap(result[item], a[item], b[item], 4 * N if item == "items" else N)


def counters(t, n):
    require(t.keys() == set(COUNTERS) and t["n"] == n, "Session counters")
    for k in COUNTERS:
        count(t[k], 1024 * n if k in ("tokens", "queries", "extra") else n)
    overlap(t["exact"], t["calls"], t["correct"], n)
    require(t["calls"] <= t["first"] and t["correct"] <= t["stopped"], "Retrieval or stop")
    require(t["calls"] + t["invalid"] <= n and t["premature"] <= t["stopped"], "Call errors")


def policy(row):
    counters(row["counts"], 4 * N)
    for k in FREE:
        groups(row[k])
        require(row[k]["items"] == row["counts"][k], "Aggregate differs from item count")
    intersect(row["exact"], row["calls"], row["correct"])
    require(all(row["calls"][k] <= row["first"][k] for k in SPLIT), "Missing first call")
    return row["exact"]["strict"]


def isolated(q):
    require(q.keys() == set(CONDITIONS), "Missing masked comparison")
    for name in CONDITIONS:
        r = q[name]
        for k in SECOND:
            groups(r[k])
        intersect(r["call"], r["field"], r["id"])
        count(r["text_for_actor"], 2 * N)
        count(r["answer_first"], 4 * N)
        require(r["field"]["items"] + r["text_for_actor"] + r["answer_first"] <= 4 * N,
                "Second action types")
    # When the ID is hidden, each field has an identical prompt with two different IDs.
    # Hiding the field cue does the same for the two operations at a given ID.
    for name, target, a, b in (("hidden_id", "id", "text", "actor"),
                                ("hidden_field", "field", "original", "swapped")):
        r = q[name][target]
        require(r[a] == r[b] == r["strict"] == 0 and r["items"] <= 2 * N, "Masked contrast leaked")


def audit(rows):
    require([r["step"] for r in rows] == list(STEPS), "Wrong horizon or reading order")
    previous = middle = None
    for r in rows:
        step = count(r["step"], STEPS[-1])
        q = r["scores"]
        count(q["familiar"], 128)
        expected = {"prefix", "familiar"}
        prefix = q["prefix"]
        for k in PREFIX:
            groups(prefix[k])
        intersect(prefix["path"], prefix["calls"], prefix["answer"])
        if step in LIVE:
            expected.update(("free", "second"))
            exact = policy(q["free"])
            isolated(q["second"])
            if previous is not None:
                expected.add("retained")
                overlap(q["retained"], previous, exact)
            if step == 6144:
                middle = exact
            if step == 12288:
                expected.add("kept_both")
                overlap(q["kept_both"], middle, exact)
            previous = exact
        if step in FULL:
            expected.update(("extra", "outside"))
            require(q["extra"].keys() == set(DETAIL), "Missing transfer condition")
            for name in DETAIL:
                policy(q["extra"][name])
            require(q["outside"].keys() == FAMILIES.keys(), "Missing original task family")
            for name, n in FAMILIES.items():
                counters(q["outside"][name], n)
        require(q.keys() == expected, "Unregistered measurements")


def checked(record, reader, arm):
    """Check one complete continuation. No training state or item IDs enter the export."""
    d, rows = record["design"], record["rows"]
    expected = dict(arch=reader, arm=arm, version="second-field-1", batch=8,
                    base=125000, parameters=30482944, checkpoint=PARENT[reader], seed=7701,
                    inputs=STREAM[arm], original=OLD, panels=PROBE, data=RECIPE, mode="compact",
                    mini=False, n=N, device="cuda", schedule=list(STEPS), live=list(LIVE), full=list(FULL))
    require(all(d[k] == v for k, v in expected.items()) and d["mini"] is False, "Wrong run")
    require("private" not in record and not record.get("restarts"), "Expected a single complete segment")
    audit(rows)
    require(d["parent_model"] == rows[0]["model"] and rows[0]["scores"]["familiar"] == 128,
            "Mismatch at continuation")
    require(len({r["model"] for r in rows}) == len(STEPS), "Duplicate reading")
    prior = (-1,) * 3
    for r in rows:
        step, loss = r["step"], r["loss"]
        cost = tuple(count(r[k], 8 * 128 * step) for k in COST)
        require(all(x > y for x, y in zip(cost, prior, strict=True)), "Non-increasing exposure")
        require(r["examples"] == 8 * step and cost[1] <= cost[0], "Training budget")
        require((math.isfinite(loss) and loss >= 0) if step else loss is None, "Interval loss")
        require(all(math.isfinite(r[t]) and r[t] >= 0 for t in ("train_s", "probe_s")), "Timing")
        prior = cost
    totals = (3212194, 1008629, 4091200) if arm == "ordinary" else (3505737, 1145024, 4476776)
    require(prior == totals, "Incorrect exposure")
    return rows


def append_groups(row, prefix, measure):
    row.update((f"{prefix}_{k}", measure[k]) for k in SPLIT)


def tables(records):
    """Allow a measured prefix of the registered order. Never silently fill missing arms."""
    require(1 <= len(records) <= len(ORDER), "Invalid number of arms")
    starts, exposure, versions = {}, {}, set()
    result = defaultdict(list)
    for record, (reader, arm) in zip(records, ORDER):
        rows = checked(record, reader, arm)
        signature = digest(rows[0]["scores"])
        require(starts.setdefault(reader, signature) == signature, "Different starting predictions")
        versions.add(record["design"]["torch"])
        for r in rows:
            step, q = r["step"], r["scores"]
            triple = tuple(r[k] for k in COST)
            key = (arm == "ordinary", step)
            require(exposure.setdefault(key, triple) == triple, "Practice budgets differ")
            common = dict(reader=reader, schedule=arm, update=step)
            curve = dict(common, examples=r["examples"], **dict(zip(COST, triple, strict=True)),
                         loss=r["loss"], train_s=r["train_s"], probe_s=r["probe_s"],
                         familiar=q["familiar"])
            curve.update(("prefix_" + k, q["prefix"][k]["strict"]) for k in PREFIX)
            result["curve"].append(curve)
            if step in LIVE:
                actual = q["free"]
                live = dict(common, retained=q.get("retained"), kept_both=q.get("kept_both"))
                for k in FREE:
                    append_groups(live, k, actual[k])
                live.update(("count_" + k, actual["counts"][k]) for k in COUNTERS)
                result["live"].append(live)
                for condition in CONDITIONS:
                    clean = q["second"][condition]
                    probe = dict(common, condition=condition, early=clean["answer_first"],
                                 default_text=clean["text_for_actor"])
                    for k in SECOND:
                        append_groups(probe, k, clean[k])
                    result["second"].append(probe)
            if step in FULL:
                for name in DETAIL:
                    panel = q["extra"][name]
                    line = dict(common, condition=name)
                    for k in FREE:
                        append_groups(line, k, panel[k])
                    line.update(("count_" + k, panel["counts"][k]) for k in COUNTERS)
                    result["transfer"].append(line)
                for task in FAMILIES:
                    m = q["outside"][task]
                    result["outside"].append(dict(common, task=task, **{k: m[k] for k in COUNTERS}))
    require(len(versions) == 1, "Different training runtime")
    return dict(result)


def csv_text(rows):
    stream = StringIO()
    writer = csv.DictWriter(stream, list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def load(paths):
    records = []
    for name in paths:
        record = json.loads(name.read_bytes())
        for row in record["rows"]:
            path = name.with_name(f"step-{row['step']}.json")
            require(json.loads(path.read_bytes()) == row, "Step mismatch")
        records.append(record)
    return tables(records)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("runs", type=Path, nargs="+", help="run.json files in registered order")
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    measured = load(args.runs)
    args.out.mkdir(exist_ok=False)
    for table, rows in measured.items():
        (args.out / f"field-{table}.csv").write_text(csv_text(rows))
