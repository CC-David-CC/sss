"""Verify practice-only allocation, matched edit counts and paired gains per reader."""

import argparse
import json
from math import isfinite
from pathlib import Path

from sss.records import file_sha256
from .audit_structured_replication import require
from .reader_binding import references

FITS = ("joint", "state", "request")
POLICIES = (*FITS, "relation", "key", "confidence", "random", "swapped", "best", "worst", "wrong")
COMPARATORS = ("request", "swapped", "random", "wrong")
INPUTS = {
    "practice": ["cdcd4fdcce71cbbd1fc6ae9bc60c7216f6efde7699b51893ec0d68ab086198f4",
                 "88e711c48b7c78237ea0942b93faeeb55f6e08871f614e25d9031b9badb6f14d"],
    "validation": ["fbde9cba2fe9eb251d5abc532fdb5c01e3b8ca7bcbd5d5a0f06047e6ff1b9fbc",
                   "c95d633d2c8d8a54a18f4701b71865da4a2175f2c30ad4707670002c68ef0750"],
}


def change(c, left, right):
    require(c["retained"]+c["gained"] == left and c["retained"]+c["lost"] == right
            and c["delta"] == left-right and min(c[k] for k in ("retained", "gained", "lost")) >= 0
            and c["lost"]+left <= 1536 and -1536 <= c["low"] <= c["high"] <= 1536, "Broken pairing")


def check_fit(n, calibration, gains, one, two):
    lost, flat, gained = gains
    require(lost+flat+gained == n and min(gains) >= 0 and 0 <= one <= n and 0 <= two <= n
            and lost <= one and gained <= n-one and gained-lost == two-one, "Wrong gain partition")
    require(set(calibration) == set(FITS), "Missing predictor")
    for v in calibration.values():
        require(v["observed"] == (two-one)/n and all(isfinite(x) for x in v.values())
                and v["error"] >= (v["observed"]-v["predicted"])**2-1e-10, "Wrong calibration")


def check_score(row):
    count, groups = row["answers"], row["groups"]
    require(0 <= groups <= 96 and groups*16 <= count <= groups+1440 and count <= row["stops"] <= 1536
            and isfinite(row["margin"]), "Impossible answer counts")
    edits = row["edits"]
    require(set(edits) == {"key", "relation", "payload", "order"}, "Incomplete edits")
    for k, v in edits.items():
        n = 384 if k in ("key", "relation") else 768
        bound = n-v["flips"] if k == "order" else v["flips"]
        require(groups*(n//96) <= v["both"] <= bound <= n, "Impossible edits")
    for both in (edits["key"]["both"]+edits["relation"]["both"], edits["order"]["both"],
                 edits["payload"]["both"]):
        require(2*both <= count <= 768+both, "Pair mismatch")


def compare(scores, contrasts, gains, controls):
    require(set(scores) == {*POLICIES, "single", "dual", "free", "same"}
            and set(contrasts) == set(scores)-{"joint", "free"}, "Missing policy")
    total = {k: v["answers"] for k, v in scores.items()}
    for k, c in contrasts.items():
        change(c, total["joint"], total[k])
    for k in POLICIES:
        v = scores[k]
        require(0 <= v["relation"] <= 384 and sum(v["by_gain"]) == 384
                and all(0 <= x <= y for x, y in zip(v["by_gain"], gains, strict=True)), "Unmatched budget")
        change(v["change"], total[k], total["single"])
        if k != "wrong":
            require(total["worst"] <= total[k] <= total["best"]
                    and v["change"]["lost"] == v["by_gain"][0]
                    and v["change"]["gained"] == v["by_gain"][2], "Wrong outcomes for selected calls")
    require(scores["relation"]["relation"] == 384 and scores["key"]["relation"] == 0
            and scores["joint"]["relation"] == scores["swapped"]["relation"] == scores["wrong"]["relation"]
            and scores["wrong"]["by_gain"] == scores["joint"]["by_gain"], "Changed request mix")
    eligible = controls and min(scores[k]["groups"] for k in ("free", "same", "dual")) >= 87
    headroom = total["best"]-max(total["request"], total["swapped"])
    passed = eligible and all(contrasts[k]["delta"] >= 16 and contrasts[k]["low"] > 0 for k in COMPARATORS)
    return dict(eligible=eligible, headroom=headroom, insufficient=headroom < 16, passed=passed)


def check(row, ref):
    require(all(row[k] == ref[k] for k in ("cell", "mode", "seed", "endpoint", "model", "panel", "torch",
                                           "device", "batch")) and row["inputs"] == INPUTS, "Wrong provenance")
    require(row["reruns"] == 384 and 0 <= row["ties"] <= 384 and isfinite(row["max_deviation"])
            and row["max_deviation"] >= 0, "Wrong execution")
    require(set(row["times"]) == {"location", "first", "decision", "extra"}, "Missing timings")
    cost = [row[k] for k in ("prepare_s", "fit_s", "analysis_s")]+list(row["times"].values())
    require(min(cost) > 0 and sum(cost) <= row["probe_s"] <= row["total_s"] <= 3600, "Invalid timing")
    p = row["practice"]
    check_fit(768, p["calibration"], p["gains"], p["first"], p["second"])
    require(abs(p["selected"]-p["first"]) <= 192 and 0 <= p["selected"] <= 768, "Practice budget")
    scores = row["scores"]
    for r in scores.values():
        check_score(r)
    require(all(scores["same"][k] == scores["free"][k] for k in ("answers", "groups", "stops", "edits")),
            "Failed recomputation control")
    check_fit(1536, row["calibration"], row["gains"], scores["single"]["answers"], scores["dual"]["answers"])
    loc = row["locations"]
    require(0 <= loc["ordered"] <= min(loc["current"], loc["previous"]) <= 1536
            and loc["ordered"] <= loc["unordered"] <= 1536 and 0 <= loc["collisions"] <= 1536
            and 16*loc["complete"] <= loc["ordered"] <= 1440+loc["complete"], "Bad helper locations")
    controls = row["controls"]
    require(set(controls) == {"scan", "blind", "shifted", "constant", "own", "diagonal"}
            and all(0 <= x <= 96 for x in controls.values()), "Invalid controls")
    passing = controls["scan"] == 96 and max(controls[k] for k in ("own", "blind", "constant", "shifted")) <= 4
    return compare(scores, row["contrasts"], row["gains"], passing)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--source", type=Path)
    a = p.parse_args()
    refs = [r for r in references() if r["cell"].startswith("packet")]
    if a.source:
        runs = []
        for ref in refs:
            path = a.source/"{seed}-{cell}-{mode}.json".format(**ref)
            require(path.stat().st_size <= 4000000, "Oversize result")
            row = json.loads(path.read_bytes())
            check(row, ref)
            runs.append(row)
        with a.path.open("x") as f:
            print(json.dumps(runs, allow_nan=False, separators=(",", ":")), file=f)
    for row, ref in zip(json.loads(a.path.read_bytes()), refs, strict=True):
        print(row["cell"], row["mode"], check(row, ref), {k: v["answers"] for k, v in row["scores"].items()})
    print(file_sha256(a.path))


if __name__ == "__main__":
    main()
