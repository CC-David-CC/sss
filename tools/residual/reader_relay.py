"""Audit alternating calls. Read private response caches only when regenerating."""

import argparse
import json
from math import isfinite
from pathlib import Path
from time import perf_counter

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_relay import DEPTHS, EDITS, PRACTICE, READERS, assess, fresh, items
from .audit_structured_replication import require
from .reader_exchange import parents
from .structured_wave import VALIDATION

CAUSAL = ("key", "relation", "payload")
N = 576


def pair(r):
    require(0 <= r["strict"] <= r["exact"] <= N and set(r["edits"]) == set(EDITS[1:]), "Bad contrast")
    for name, e in r["edits"].items():
        require(0 <= e["flips"] <= N and r["strict"] <= e["both"] <= r["exact"]
                and e["both"] <= (e["flips"] if name in CAUSAL else N-e["flips"]), "Impossible pair")


def check_row(row, baseline):
    d, complete = row["depth"], row["strict_path"]
    free = row["free"]
    require(d in DEPTHS and row["logical_calls"] == d*N*len(EDITS)
            and 0 <= complete <= free["strict"] and 0 <= row["path"] <= free["exact"]
            and complete <= row["path"] and row["recovered"] == free["exact"]-row["path"]
            and 0 <= row["malformed"] <= N-free["exact"]
            and len(row["first_error"]) == d and min(row["first_error"]) >= 0
            and sum(row["first_error"]) == N-row["path"], "Inconsistent path")
    require(set(row["order"]) == {"equal", "different"}
            and sum(x["n"] for x in row["order"].values()) == 288, "Missing order pair")
    for k, v in row["order"].items():
        require(0 <= v["flips"] <= v["n"] and 0 <= v["both"] <= (
            v["flips"] if k == "different" else v["n"]-v["flips"]), "Bad order")
    controls = row["controls"]
    require(set(controls) == {"solver", "wrong", "constant", "passthrough"} |
            ({"teacher", "shift", "shuffle", "zero"} if d > 1 else set()), "Missing control")
    for score in (free, *controls.values()):
        pair(score)
    require(controls["solver"]["strict"] == N and controls["wrong"]["strict"] == 0,
            "Broken independent solver")
    held, lost, gained = (row[k] for k in ("held", "lost", "gained"))
    require(min(held, lost, gained) >= 0 and held+lost+gained <= N and held+gained == complete
            and held+lost == baseline["strict_path"] and row["change"]["delta"] == gained-lost
            and -N <= row["change"]["low"] <= row["change"]["high"] <= N, "Wrong substitution counts")
    if d == 1 or row["first"] == row["second"]:
        require(lost == gained == 0 and free == baseline["free"], "Changed homogeneous or single call")
    if d == 1:
        require(row["path"] == free["exact"] and complete == free["strict"], "Single call mismatch")


def audit(report):
    pins = parents()
    fingerprint = digest([v.tokens() for v in items(fresh()).values()])
    require(report["assessment_s"] > 0 and set(report) == {"readers", "rows", "assessment_s"}, "Bad report")
    for name, r in zip(READERS, report["readers"], strict=True):
        key = (7311, "packet_on", name) if name in ("repeat", "new") else (7611, name, "single")
        require(set(r) == {"name", "seed", "cell", "mode", "model", "endpoint", "panel", "device", "torch",
                           "batch", "probe_s", "total_s", "relay", "practice_stream", "calls", "seconds", "prepare_s"}
                and r["name"] == name and key == (r["seed"], r["cell"], r["mode"])
                and (r["endpoint"], r["model"]) == pins[key] and r["panel"] == VALIDATION
                and r["batch"] == 16 and r["device"] == "cpu" and r["relay"] == fingerprint
                and r["practice_stream"] == PRACTICE and 0 < r["prepare_s"] < r["total_s"] <= 1800
                and 0 < sum(r["seconds"].values()) <= r["probe_s"] <= r["total_s"]
                and set(r["calls"]) == set(r["seconds"]) == {"original", "recoded"}, "Reader mismatch")
        for counts in r["calls"].values():
            require(counts["calls"] == 2304 and len(counts["stages"]) == 4 and
                    0 <= max(counts["invalid"], counts["missing_stop"]) <= counts["malformed"] <= 2304,
                    "Invalid one-call count")
            for stage in counts["stages"]:
                require(all(0 <= stage[k] <= 2304 for k in ("symbol", "native", "helper"))
                        and isfinite(stage["margin"]), "Missing stage")
    rows = {(r["depth"], r["first"], r["second"]): r for r in report["rows"]}
    expected = {(d, a, b) for d in DEPTHS for a in READERS for b in READERS}
    require(set(rows) == expected and len(rows) == len(report["rows"]), "Missing crossing")
    for (depth, a, b), row in rows.items():
        check_row(row, rows[depth, a, a])
        if depth > 1:
            final = a if depth % 2 else b
            require(row["controls"] == rows[depth, final, final]["controls"], "Wrong final reader")
    return rows


def reduce(root):
    bank = items(fresh())
    readers, caches = [], {}
    for name in READERS:
        r = json.loads((root/f"{name}.json").read_bytes())
        caches[name] = dict(zip(bank, r.pop("private_cache"), strict=True))
        readers.append(r)
    start = perf_counter()
    rows = assess(bank, caches)
    return dict(readers=readers, rows=rows, assessment_s=perf_counter()-start)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--source", type=Path)
    args = p.parse_args()
    if args.source:
        report = reduce(args.source)
        audit(report)
        with args.path.open("x") as f:
            print(json.dumps(report, allow_nan=False, separators=(",", ":")), file=f)
    rows = audit(json.loads(args.path.read_bytes()))
    print(file_sha256(args.path))
    for depth in DEPTHS:
        print("Depth", depth)
        for name in READERS:
            print(name, [rows[depth, name, b]["strict_path"] for b in READERS])


if __name__ == "__main__":
    main()
