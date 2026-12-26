"""Audit erasure outcomes and require the original two-write effect before interpretation."""

import argparse
import json
from pathlib import Path

from sss.records import file_sha256
from .audit_structured_replication import require
from .reader_binding import references
from .reader_crossing import check_arm
from .reader_exchange import interval, turnover
from .reader_refresh import identical
from .reader_retarget import locations

INPUTS = ["c5c1fa0f00da95d8fa71b4a0a509af18049ac0683e493f98115cce8d0bbc2180",
          "97eb559fcaebb48c9318abeb428a1feff591d43b1fbfe59860c6b7fce073a6f1"]
ARMS = ("free", "same", "cross", "single", "zero", "mean", "dual", "sham", "zero_offset", "mean_offset",
        "dual_offset", "sham_offset", "current", "early", "late")
PAIRS = {k+"-single" for k in ARMS if k != "single"} | {
    "dual-zero", "dual-mean", "dual-dual_offset", "zero-zero_offset", "zero-current",
    "mean-mean_offset", "early-late"}


def assess(groups, changes, controls):
    require(set(groups) == set(ARMS) and set(changes) == PAIRS, "Missing arm or contrast")
    wins = set()
    for key, change in changes.items():
        a, b = key.split("-")
        interval(change, groups[a]-groups[b])
        turnover(change, groups[b], groups[a])
        if key.startswith("sham"):
            require(change["lost"] == change["gained"] == 0, "Sham changed strict families")
        if change["delta"] >= 5 and change["low"] > 0:
            wins.add(key)
    eligible = controls and min(groups["free"], groups["dual"]) >= 44 and {
        "dual-single", "dual-dual_offset"} <= wins
    erase = groups["zero"] >= 44 and {"zero-single", "zero-current", "zero-zero_offset"} <= wins
    rewrite = {"dual-zero", "dual-mean"} <= wins
    return dict(controls=controls, eligible=eligible, erase=eligible and erase, rewrite=eligible and rewrite)


def check(row, ref):
    require(row["inputs"] == INPUTS and all(row[k] == ref[k] for k in (
        "seed", "cell", "mode", "endpoint", "model", "panel", "device", "torch", "batch")), "Changed source")
    locations(row["locations"])
    c = row["controls"]
    require(set(c) == {"scan", "blind", "own", "shifted", "constant", "diagonal"}
            and all(0 <= n <= 48 for n in c.values()), "Missing input control")
    controls = c["scan"] == 48 and max(c[k] for k in ("blind", "own", "shifted", "constant")) <= 2
    scores = row["scores"]
    require(set(scores) == set(ARMS), "Wrong conditions")
    free = scores["free"]
    for name, arm in scores.items():
        check_arm(arm, "free" if name == "free" else "cross", free)
        distinct, most = arm["distinct"], arm["most_common"]
        require(1 <= distinct <= 32 and most*distinct >= 768 and most+distinct <= 769, "Bad concentration")
        require(sum(arm["by_request"]) == arm["answers"], "Request mismatch")
        for key, total in zip(("key", "relation"), arm["by_request"], strict=True):
            both = arm["edits"][key]["both"]
            require(2*both <= total <= 192+both, "Unpaired header")
    require(all(scores["same"][k] == free[k] for k in (
        "answers", "by_request", "stops", "edits", "groups", "distinct", "most_common")), "Replay drift")
    for key in ("sham", "sham_offset"):
        require(identical(scores["single"], scores[key]) and all(
            scores["single"][k] == scores[key][k] for k in ("by_request", "distinct", "most_common")),
            "Stale write changed answers")
    cost = row["prepare_s"]+row["selection_s"]+sum(r["seconds"] for r in scores.values())
    require(min(row["prepare_s"], row["selection_s"]) > 0 and cost <= row["probe_s"] <= row["total_s"] <= 2700,
            "Invalid time")
    return assess({k: a["groups"] for k, a in scores.items()}, row["effects"], controls)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--source", type=Path)
    a = p.parse_args()
    refs = [r for r in references() if r["cell"].startswith("packet")]
    require(len(refs) == 4, "Incomplete references")
    if a.source:
        rows = []
        for ref in refs:
            path = a.source/"{seed}-{cell}-{mode}.json".format(**ref)
            require(path.stat().st_size <= 4_000_000, "Too large")
            row = json.loads(path.read_bytes())
            check(row, ref)
            rows.append(row)
        with a.path.open("x") as output:
            print(json.dumps(rows, allow_nan=False, separators=(",", ":")), file=output)
    for ref, row in zip(refs, json.loads(a.path.read_bytes()), strict=True):
        print(row["cell"], row["mode"], check(row, ref), [row["scores"][k]["groups"] for k in ARMS])
    print(file_sha256(a.path))


if __name__ == "__main__":
    main()
