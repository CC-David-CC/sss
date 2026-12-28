"""Certify independent live execution of the fading instruction loss experiment."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.ledger import key, put, regular, sha, stable
from .position_live_report import measure, seconds
from .slot_learning import PANELS, ROOT


CODE = "0a088c72779107b3a63c4ad1cebf62e586b1d47140be2e25a84d46e3b01c88f0"
PLAN = "fee9dcaedc8a6bc3e06d1acf2a1a492471951ccc4b38e0f6a1e17debf3743a16"
STUDY = "f9b85b32c8b5fafeeaa7cecd521a4145f39b8ba74501c4b0f5de48fbfa6b3ee1"
FILES = {
    "E2-ONLINE/scores.json": "641eb859f1f04a5a46b6280d740218478a646c93464cd751e113e8f62c57fbca",
    "E2-READERS/controls.json": "1df72ee7b129033673babd84fcfd240b9cc6972a84c6c34e6a04c8b9e15a70ab",
    "slot-pairs.json": "20baa2c73444d4dd5c6ca976c4d68cc6117231e3ff99bf7a6025fb1f94612ffd",
    "banks.json": "d0dac4d66ca41fbee0599b61407c18fe7b244bde8cb464982626429dd8003f68",
    "controller.json": "763e61148234b8e9d7129456746b7b5171db6d07499167c33197c501e1e5b683",
}
STEPS = ("9216", "12288")
MODES = ("unchanged", "shift")
ORDERS = ("AA", "AB", "BA", "BB")
METRICS = ("original", "endpoint", "strict", "in_family")
SEEDS = (7612, 7613, 7614)


def sources():
    stable(ROOT/"E2-SLOT-ONLINE.md", PLAN)
    stable(ROOT/"E2-SLOT-LEARNING.md", STUDY)
    return {k: json.loads(stable(ROOT/k, v)) for k, v in FILES.items()}


def binding(ref, seed, cfg):
    panel = cfg["panel"]
    need(seed in SEEDS and panel in PANELS, "Unregistered panel")
    anchors = ref["E2-READERS/controls.json"]["readers"]
    parent, = [r for r in anchors if r["seed"] == seed]
    pins = ref["slot-pairs.json"]
    order = ref["controller.json"]["seeds"][str(seed)]["requests_by_arm"]["binary"]
    bank = ref["banks.json"]["binary/"+panel]
    expected = dict(plan=PLAN, study=STUDY, training=pins["code"]["treatment"],
                    history=pins["seeds"][str(seed)]["treatment"], reader=parent["model"], panel=panel,
                    receipts=cfg["receipts"], models=cfg["models"], tape=cfg["tape"])
    need(cfg == expected and sha(cfg["tape"]) and set(cfg["models"]) == set(STEPS)
         and type(cfg["receipts"]) is list
         and all(map(sha, cfg["models"].values())) and len(cfg["receipts"]) == 2
         and all(map(sha, cfg["receipts"])) and len(set(cfg["receipts"])) == 2, "Unbound treatment")
    return key("E2-slot-live", digest(cfg), parent["checkpoint"], "binary", 30451712, seed, order, bank)


def count(n, maximum=576):
    need(type(n) is int and 0 <= n <= maximum, "Invalid count")
    return n


def turnover(earlier, later, rows):
    need(set(rows) == set(ORDERS), "Missing order")
    for order, by_metric in rows.items():
        need(set(by_metric) == set(METRICS), "Missing outcome")
        for metric, parts in by_metric.items():
            need(set(parts) == {"kept", "gained", "lost", "neither"}
                 and sum(count(n) for n in parts.values()) == 576
                 and parts["kept"]+parts["lost"] == earlier[order][metric]
                 and parts["kept"]+parts["gained"] == later[order][metric], "Inconsistent turnover")
    return rows


def reading(row, mode, model):
    need(row["shifted"] is (mode == "shift") and row["model"] == model
         and all(sha(row[k]) for k in ("decisions", "groups", "ids")), "Changed policy or condition")
    scores = {}
    for name in ORDERS:
        raw = row["scores"][name]
        need(raw["groups"] == 576 and raw["strict"] <= raw["in_family"] <= raw["original"]
             <= raw["endpoint"], "Inconsistent path counts")
        scores[name] = {k: count(raw[k]) for k in METRICS}
    calls = count(row["scores"]["all"]["calls"], 27648)
    need(calls == sum(count(row["scores"][o]["calls"], 6912) for o in ORDERS), "Call mismatch")
    return dict(scores=scores, calls=calls, online=measure(row["online"], True, calls),
                cached=measure(row["cached"], False, calls), decisions=row["decisions"],
                groups=row["groups"], ids=row["ids"], attention=digest(row["attention"]))


def extract(folder, ref):
    need(folder.resolve() == folder and sha(folder.name), "Wrong directory")
    receipt = folder/"complete.json"
    need(0 < regular(receipt)[2] < 16384, "Bad seal")
    stamp = sha256(receipt.read_bytes()).hexdigest()
    meta = json.loads(stable(receipt, stamp))
    pin = meta["summary"]["sha256"]
    path = folder/"private.json"
    need(0 < regular(path)[2] < 1048576, "Bad summary")
    data = json.loads(stable(path, pin))
    cfg, seed = data["config"], meta["identity"]["seed"]
    mark = binding(ref, seed, cfg)
    need(meta["status"] == "COMPLETE" and meta["step"] == 49152 and meta["save"] == mark["parent"]
         and meta["summary"]["file"] == path.name and meta["code"] == data["source"] == CODE
         and meta["identity"] == mark and folder.name == meta["run_id"] == digest(mark)
         and data["reader"] == cfg["reader"], "Changed reader or run")
    proof = data["census"]
    need(proof["calls"] == 4608 and proof["pin"] == cfg["tape"]
         and set(data["results"]) == set(data["retention"]) == set(MODES), "Incomplete comparison")
    results, retention, ids, calls = {}, {}, set(), 0
    elapsed = seconds(proof["elapsed_s"])
    for mode in MODES:
        rows = data["results"][mode]
        need(set(rows) == set(STEPS), "Missing checkpoint")
        clean = {s: reading(rows[s], mode, cfg["models"][s]) for s in STEPS}
        for line in clean.values():
            ids.add(line["ids"])
            calls += line["calls"]
            elapsed += line["online"]["elapsed_s"] + line["cached"]["elapsed_s"]
        results[mode] = clean
        retention[mode] = turnover(*(clean[s]["scores"] for s in STEPS), data["retention"][mode])
    need(len(ids) == 1 and calls == data["lookups"] and calls+4608 == data["calls"]
         and elapsed <= seconds(data["evaluation_s"]) <= 1020, "Identity or timing mismatch")
    return dict(seed=seed, config=cfg, run=folder.name, receipt=stamp, summary=pin, source=CODE,
                results=results, retention=retention, census_s=proof["elapsed_s"], census_calls=4608,
                setup_s=seconds(data["setup_s"]), evaluation_s=data["evaluation_s"], calls=calls+4608)


def compare(item, ref):
    seed, cfg = item["seed"], item["config"]
    control = ref["E2-ONLINE/scores.json"][f'{seed}/{cfg["panel"]}']["controller"]["binary"]
    rows = {}
    for family, orders in (("BA", ("BA",)), ("familiar", ("AA", "AB", "BB"))):
        base = control["retention"][family]
        n = 576*len(orders)
        need(base["n"] == n, "Different control panel")
        native = count(base["strict"]["retained"], n)
        supplied = ref["E2-ONLINE/scores.json"][f'{seed}/{cfg["panel"]}']["supplied"]["binary"]
        positive = supplied["plain"]["counts"][family]
        need(positive["groups"] == n, "Wrong supplied denominator")
        kept, shifted = [sum(item["retention"][m][o]["strict"]["kept"] for o in orders) for m in MODES]
        rows[family] = dict(n=n, action_only=native, taught=kept, difference=kept-native,
                            supplied_single=count(positive["strict"], n), shifted=shifted,
                            passes=10*kept >= 9*n)
    return rows


def assemble(items, ref):
    grid = {}
    for item in items:
        cfg, seed = item["config"], item["seed"]
        k = f'{seed}/{cfg["panel"]}'
        need(k not in grid and item["run"] == digest(binding(ref, seed, cfg))
             and item["source"] == CODE, "Repeated or mismatched live run")
        grid[k] = dict(item, comparison=compare(item, ref))
    need(set(grid) == {f"{s}/{p}" for s in SEEDS for p in PANELS}, "Incomplete grid")
    for seed in SEEDS:
        a, b = [grid[f"{seed}/{p}"]["config"] for p in PANELS]
        need(all(a[k] == b[k] for k in ("receipts", "models", "history", "reader"))
             and a["tape"] != b["tape"], "Unpaired panels")
    return dict(version=1, grid=dict(sorted(grid.items())), anchors=FILES,
                calls=sum(v["calls"] for v in grid.values()),
                threshold_pass=all(r["passes"] for v in grid.values() for r in v["comparison"].values()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("folders", nargs=6, type=Path)
    args = parser.parse_args()
    ref = sources()
    report = assemble([extract(f.resolve(), ref) for f in args.folders], ref)
    if args.output.exists():
        need(json.loads(args.output.read_bytes()) == report, "Different public report")
    else:
        put(args.output, report)
    print("Verified", report["calls"], "calls, strict threshold", report["threshold_pass"])


if __name__ == "__main__":
    main()
