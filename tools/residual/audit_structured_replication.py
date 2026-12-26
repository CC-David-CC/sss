"""Reduce and verify the paired replication. Keep all family masks private."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path
from random import Random

from sss.records import digest
from sss.suites.ascii_school.structured_replication import SEEDS, SIZES, assessment, development, fingerprint
from sss.suites.ascii_school.structured_teaching import NUISANCE, RELEVANT
from .structured_smoke import CELLS, ROOT, turnover
from .audit_structured_locator import MODES, require

PUBLIC = ROOT.parent / "replication"
RUNS = [(n, seed, cell) for n in SIZES for seed in SEEDS for cell in (CELLS[:2] if n == 1 else CELLS[2:])]
PAIRS = [("packet_off", "sequence_off"), ("packet_on", "sequence_on"),
         ("sequence_on", "sequence_off"), ("packet_on", "packet_off")]
SECONDARY = {"rows": ("attention", "permuted"), "answers": ("free", "wrong", "permuted")}


def difference(a, b):
    require(len(a) == len(b) == 96 and set(a+b) <= {0, 1}, "Wrong family mask")
    return [x-y for x, y in zip(a, b, strict=True)]


def paired(deltas):
    require(len(deltas) == 3 and all(len(x) == 96 for x in deltas), "Missing pairs")
    rng = Random(7311)
    draws = []
    for _ in range(2000):
        seeds = rng.choices(deltas, k=3)
        idx = rng.choices(range(96), k=96)
        draws.append(sum(seed[i] for seed in seeds for i in idx))
    draws.sort()
    return dict(counts=list(map(sum, deltas)), total=sum(map(sum, deltas)), low=draws[49], high=draws[1949])


def reduce_eval(r, previous=None):
    last = r["stages"][-1]
    for field, metric in (("groups", "groups"), ("correct", "exact")):
        require(len(r[field]) == last["count"] and set(r[field]) <= {0, 1}
                and sum(r[field]) == last[metric], "Unmatched pass mask")
    row = {k: r[k] for k in ("step", "model", "stages", "patches")}
    row["controls"] = {k: {a: score[a] for a in ("exact", "groups", "unique")}
                       for k, score in {**r["controls"], **r["negative"]}.items()}
    row["wrong_flips"] = r["controls"]["dynamic_wrong"]["edits"]["needed"]["flips"]
    if "panel" in r:
        row.update({k: r[k] for k in ("panel", "peak", "elapsed")})
        if "locator" in r:
            loc = r["locator"]
            require((r["step"], r["model"]) == (loc["step"], loc["model"]), "Unmatched locator")
            row.update(forced=loc["patches"], effect=loc["group_effect"])
            row["locator"] = []
            for stage, native in zip(loc["stages"], row["stages"], strict=True):
                require(all(stage["free"][k] == native[k] for k in ("common", "exact", "groups", "stop", "unique")),
                        "Unmatched native run")
                reduced = {k: stage[k] for k in ("mass", "match", "agree", "row_effect")}
                reduced["locations"] = {}
                for name, x in stage["locations"].items():
                    item = {k: x[k] for k in ("rows", "all_rows", "row_and_answer", "wrong_row_correct")}
                    item["direct"] = {k: x["direct"][k] for k in ("exact", "groups", "common")}
                    reduced["locations"][name] = item
                row["locator"].append(reduced)
    else:
        row.update({k: r[k] for k in ("train_s", "probe_s", "practice")})
        row["first"] = sum(r["first"])
        row["recent"] = sum(r["recent"]) if r["recent"] is not None else None
        if previous:
            row["change"] = {k: turnover(previous[k], r[k]) for k in ("correct", "groups", "first")}
    return row


def reduce(source, replay):
    runs, main, secondary = [], {}, {}
    for n, seed, cell in RUNS:
        name = f"{n}-{seed}-{cell}.json"
        raw = json.loads((source / name).read_bytes())
        row = {k: raw[k] for k in ("size", "seed", "cell", "torch", "initial", "order", "practice",
                                   "validation", "parameters", "train_tokens", "restart", "peak", "elapsed",
                                   "generation_s", "development_s")}
        steps = raw["rows"]
        row["rows"] = [reduce_eval(r, steps[i-1] if i else None) for i, r in enumerate(steps)]
        row["heldout"] = reduce_eval(raw["heldout"])
        runs.append(row)
        if n == 4:
            main[seed, cell] = raw["heldout"]["groups"]
        if n == 24 and cell == "packet_on":
            masks = json.loads((replay / name).read_bytes())
            held = row["heldout"]
            require(masks["model"] == held["model"] and masks["answers"]["free"] == raw["heldout"]["groups"],
                    "Wrong secondary replay")
            secondary[seed] = masks
    summary = {}
    for a, b in PAIRS:
        summary[a+"-"+b] = paired([difference(main[s, a], main[s, b]) for s in SEEDS])
    for field, controls in SECONDARY.items():
        for name in controls:
            summary[field+"-"+name] = paired([difference(secondary[s][field]["trace"], secondary[s][field][name])
                                               for s in SEEDS])
    return summary, runs


def behavior(s, n, copy):
    edits = s["edits"]
    require(set(edits) == ({"ids", "needed"} if copy else set(RELEVANT+NUISANCE))
            and 0 <= s["groups"] <= s["exact"] <= s["stop"] <= s["count"] == n
            and 1 <= s["unique"] <= n, "Invalid counts")
    for name, e in edits.items():
        bound = e["flips"] if name in RELEVANT else n-e["flips"]
        require(0 <= bound <= n and s["groups"] <= e["both"] <= min(bound, s["exact"], e["correct"])
                and e["correct"] <= n, "Impossible edit")
    c = s["common"]
    require(c["complete"] == s["groups"] and c["families"] == n and c["total"] == (1+len(edits))*n
            and c["exact"] == s["exact"]+sum(e["correct"] for e in edits.values()), "Common score")
    for kind, keys in (("relevant", RELEVANT), ("nuisance", NUISANCE)):
        for metric in ("flips", "both"):
            require(c[kind][metric] == sum(edits[k][metric] for k in keys if k in edits), "Contrast mismatch")


def check_eval(r, n, size):
    require(len(r["stages"]) == 4, "Missing stages")
    for s in r["stages"]:
        behavior(s, n, size == 1)
        require(0 <= s["top_row"] <= n and 0 <= s["support_mass"] <= 1.000001, "Invalid native location")
    c = r["controls"]
    require(set(c) == {"oracle", "constant", "permutation", "dynamic_wrong", "blind", "permuted"}
            and c["oracle"]["groups"] == n and c["blind"]["unique"] == 1 and r["wrong_flips"] == n
            and all(c[k]["groups"] == 0 for k in ("constant", "blind", "dynamic_wrong")), "Broken controls")
    for p in r["patches"].values():
        require(0 <= p["exact"] == s["exact"]+p["rescued"]-p["lost"] <= n, "Invalid rescue")
    if n == 48 or size == 1:
        return
    for loc, native in zip(r["locator"], r["stages"], strict=True):
        q = loc["locations"]
        require(set(q) == MODES and q["oracle"]["all_rows"] == q["oracle"]["direct"]["groups"] == n
                and q["wrong"]["rows"] == 0 and (size == 24 or q["wrong"]["direct"]["exact"] == 0)
                and q["attention"]["rows"] == native["top_row"], "Broken location controls")
        for x in q.values():
            require(0 <= x["all_rows"] <= x["rows"] <= x["direct"]["exact"] <= n
                    and x["all_rows"] <= x["direct"]["groups"] <= x["direct"]["exact"]
                    and x["row_and_answer"] <= x["rows"]
                    and x["row_and_answer"]+x["wrong_row_correct"] == native["exact"], "Locator overlap")
    require(set(r["forced"]) == MODES, "Missing intervention")
    for name, p in r["forced"].items():
        behavior(p["scores"], n, False)
        for key, prefix in (("exact", ""), ("groups", "groups_")):
            require(p["scores"][key] == s[key]+p[prefix+"rescued"]-p[prefix+"lost"], "Unmatched patch")
        if name in ("oracle", "wrong"):
            require(p["scores"]["exact"] == r["patches"]["support" if name == "oracle" else name]["exact"],
                    "Changed row patch")


def designs():
    inputs, val = development()
    fresh = assessment()
    result = {}
    for size in SIZES:
        for seed in SEEDS:
            rng = Random(seed)
            ids = [i+offset for offset in range(0, len(inputs[size]), 768) for i in rng.sample(range(768), 768)]
            result[size, seed] = (digest(ids), digest([asdict(inputs[size][i]) for i in ids]),
                                  fingerprint(val[size]), fingerprint(fresh[size]))
    return result


def verify(summary, runs, rebuild=False):
    require([(r["size"], r["seed"], r["cell"]) for r in runs] == RUNS, "Incomplete replication")
    plans = designs() if rebuild else {}
    initial, panels, indexed = {}, {}, {}
    for r in runs:
        size, seed, cell = r["size"], r["seed"], r["cell"]
        h = r["heldout"]
        key = size, seed
        plan = (r["order"], r["practice"], r["validation"], h["panel"])
        require(plan == plans.setdefault(key, plan) and plan[2:] == panels.setdefault(size, plan[2:])
                and plan[2] != plan[3], "Changed panels")
        steps = [0, 32, 96] if size == 1 else [0, 96, 384, 768]
        require(r["initial"] == initial.setdefault(seed, r["initial"]) == r["rows"][0]["model"]
                and r["restart"]["split"] == 1 and r["restart"]["step"] == 2
                and r["parameters"] == 30451712 and r["train_tokens"] == steps[-1]*8*(4+4*size)
                and [x["step"] for x in r["rows"]] == steps and h["step"] == steps[-1]
                and h["model"] == r["rows"][-1]["model"] and min(r["peak"], h["peak"], h["elapsed"]) > 0,
                "Changed training or assessment identity")
        last = None
        for t in r["rows"]:
            check_eval(t, 48, size)
            if last:
                require(last["train_s"] < t["train_s"] < r["elapsed"], "Invalid training time")
                for field, metric in (("correct", "exact"), ("groups", "groups"), ("first", "first")):
                    a, b = (x if field == "first" else x["stages"][-1] for x in (last, t))
                    change = t["change"][field]
                    require(a[metric] == change["retained"]+change["lost"]
                            and b[metric] == change["retained"]+change["gained"]
                            and min(change.values()) >= 0 and sum(change.values()) <= 48, "Mismatched retention")
            last = t
        check_eval(h, 96, size)
        indexed[size, seed, cell] = h
    require(len(set(initial.values())) == 3, "Duplicate seeds")
    expected = {}
    for a, b in PAIRS:
        expected[a+"-"+b] = [indexed[4, s, a]["stages"][-1]["groups"]-indexed[4, s, b]["stages"][-1]["groups"]
                              for s in SEEDS]
    for metric, names in SECONDARY.items():
        for name in names:
            values = []
            for seed in SEEDS:
                h = indexed[24, seed, "packet_on"]
                if metric == "rows":
                    loc = h["locator"][-1]["locations"]
                    values.append(loc["trace"]["rows"]-loc[name]["rows"])
                else:
                    ref = h["stages"][-1] if name == "free" else h["forced"][name]["scores"]
                    values.append(h["forced"]["trace"]["scores"]["groups"]-ref["groups"])
            expected[metric+"-"+name] = values
    require(set(summary) == set(expected), "Missing contrast")
    for key, values in expected.items():
        e = summary[key]
        require(e["counts"] == values and e["total"] == sum(values)
                and -288 <= e["low"] <= e["high"] <= 288, "Unpaired result")
    return runs


def audit(root=PUBLIC, rebuild=False):
    summary = json.loads((root / "summary.json").read_bytes())
    rows = list(map(json.loads, (root / "curves.jsonl").read_text().splitlines()))
    return verify(summary, rows, rebuild)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--source", nargs=2, type=Path, metavar=("RUNS", "MASKS"))
    p.add_argument("--root", type=Path, default=PUBLIC)
    p.add_argument("--rebuild", action="store_true")
    args = p.parse_args()
    if args.source:
        summary, runs = reduce(*args.source)
        verify(summary, runs)
        for filename, rows in (("summary.json", [summary]), ("curves.jsonl", runs)):
            with (args.root / filename).open("x") as f:
                for row in rows:
                    f.write(json.dumps(row, allow_nan=False, separators=(",", ":"))+"\n")
    for r in audit(args.root, args.rebuild):
        h = r["heldout"]
        z = h["stages"][-1]
        print(r["size"], r["seed"], r["cell"], z["exact"], z["groups"], h["patches"]["support"]["exact"],
              h["patches"].get("wrong", h["patches"]["closed"])["exact"])
