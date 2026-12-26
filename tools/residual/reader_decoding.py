"""Join aggregate probes to audited training identities. No activations required."""

import argparse
import json
from math import isfinite
from pathlib import Path
from random import Random

from sss.records import file_sha256
from sss.suites.ascii_school.reader_address import tables as replication
from sss.suites.ascii_school.reader_compose import tables, training
from .audit_structured_replication import require
from .reader_address import audit as address
from .reader_compose import check_score
from .reader_credit import audit as screen

BLOCKS = ("block2", "block4", "block6", "block8")
FEATURES = (*BLOCKS, "read4", "constant", "query", "solver")
CELLS = {"packet_baseline", "packet_route", "sequence_baseline", "sequence_route",
         "sequence_payload", "sequence_payload_shift"}
ROOT = Path(__file__).resolve().parents[2]/"docs/residual/reader-transfer/paired"


def agreement(graphs):
    y = [r.answer() for r in training(graphs, True)]
    perm = Random(7620).sample(range(len(y)), len(y))
    return dict(practice=len(y), shift=sum(v == y[j-1] for j, v in enumerate(y)),
                shuffle=sum(v == y[i] for v, i in zip(y, perm, strict=True)))


def check_symbols(t):
    require(0 <= t["practice"] <= 1536 and 0 <= t["strict"] <= t["exact"] <= 1152
            and 1 <= t["distinct"] <= 256 and isfinite(t["margin"]), "Invalid symbol counts")
    require(set(t["edits"]) == {"key", "first", "order", "alternative"}, "Missing edit")
    for name, edit in t["edits"].items():
        bound = edit["flips"] if name in ("key", "first") else 1152-edit["flips"]
        require(0 <= bound <= 1152 and t["strict"] <= edit["both"] <= min(t["exact"], bound),
                "Impossible symbol pair")


def check(run, probe, counts):
    d, row = run["design"], run["rows"][-1]
    require((probe["seed"], probe["cell"], probe["checkpoint"], probe["model"], probe["tables"])
            == (d["seed"], d["cell"], run["sha256"], row["model"], d["tables"]), "Wrong identity")
    require(probe["device"] == "cpu" and probe["batch"] == 16 and probe["torch"] == d["torch"]
            and 0 < probe["probe_s"] <= probe["total_s"] <= 1800, "Wrong settings or budget")
    require(probe["agreements"] == counts, "Changed practice labels")
    ref = row["scores"]["validation"]["cells"]["familiar"]["stages"][-1]
    free = probe["free"]
    check_score(free, 1152, True)
    match = {k: free[k] == ref[k] for k in ("exact", "stop", "strict", "common")}
    match["edits"] = all(free["edits"][k][v] == ref["edits"][k][v]
                         for k in ref["edits"] for v in ("both", "flips"))
    require(match == probe["cpu_match"], "Incorrect CPU comparison")
    tied = probe["tied"]
    require(set(tied) == set(BLOCKS) and set(probe["probes"]) == set(FEATURES), "Missing feature")
    for t in tied.values():
        check_symbols(t)
    require(all(free[k] <= tied["block8"][k] for k in ("practice", "exact", "strict")),
            "Stop cannot rescue a symbol")
    for name, p in probe["probes"].items():
        require(0 <= p["rank"] <= 512 and isfinite(p["ridge"]) and p["ridge"] >= 1e-8, "Invalid fit")
        scores = p["scores"]
        require(set(scores) == {"practice", "shift", "shuffle"}, "Missing label control")
        for s in scores.values():
            check_symbols(s)
            require(s["distinct"] <= 12, "Invalid vocabulary")
        refs = {k: scores[k] for k in ("shift", "shuffle")}
        if name in tied:
            refs["decoder"] = tied[name]
        require(set(p["compare"]) == set(refs), "Missing comparison")
        for k, other in refs.items():
            c = p["compare"][k]
            require(c["delta"] == scores["practice"]["strict"]-other["strict"]
                    and -1152 <= c["low"] <= c["high"] <= 1152, "Invalid comparison")
    p = probe["probes"]
    strict = {k: v["scores"]["practice"]["strict"] for k, v in p.items()}
    control = strict["solver"] == 1152 and max(strict["query"], strict["constant"])*20 <= 1152
    eligible = all(match.values()) and control and free["strict"]*10 < 9*1152
    leads = [k for k in BLOCKS if eligible and strict[k]*10 >= 9*1152
             and all(20*c["delta"] >= 1152 for c in p[k]["compare"].values())]
    return dict(replay=all(match.values()), controls=control, leads=leads)


def read(paths):
    return [json.loads(line) for path in paths for line in path.read_bytes().splitlines()]


def references(paths):
    runs = read([ROOT/"credit-route.jsonl"])
    screen(runs, "route")
    if paths:
        extra = read(paths)
        address(extra, len(extra)//3)
        runs.extend(extra)
    return [r for r in runs if r["design"]["cell"] in CELLS]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("reports", type=Path, nargs="+")
    p.add_argument("--address", type=Path, nargs="+", default=[])
    p.add_argument("--source", type=Path)
    args = p.parse_args()
    refs = references(args.address)
    counts = {True: agreement(tables()), False: agreement(replication())}
    if args.source:
        rows = []
        for r in refs:
            d = r["design"]
            path = args.source/f'{d["seed"]}-{d["cell"]}.json'
            require(path.stat().st_size <= 5_000_000, "Exceeded size")
            item = json.loads(path.read_bytes())
            check(r, item, counts[d["seed"] == 7611])
            rows.append(item)
        prior = read(args.reports[:-1])
        require(rows[:len(prior)] == prior and len(prior) < len(rows), "Different or empty extension")
        with args.reports[-1].open("x") as f:
            for item in rows[len(prior):]:
                print(json.dumps(item, allow_nan=False, separators=(",", ":")), file=f)
    for ref, item in zip(refs, read(args.reports), strict=True):
        result = check(ref, item, counts[item["seed"] == 7611])
        print(item["seed"], item["cell"], item["free"]["strict"],
              [item["probes"][k]["scores"]["practice"]["strict"] for k in FEATURES], result)
    for path in args.reports:
        print(file_sha256(path))


if __name__ == "__main__":
    main()
