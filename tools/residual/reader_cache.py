"""Verify partial packet renewal, counting replay failures independently of accuracy."""

import argparse
import json
from math import isclose, isfinite
from pathlib import Path

from sss.records import file_sha256
from .audit_structured_replication import require
from .reader_binding import references
from .reader_crossing import check_arm
from .reader_exchange import interval, turnover

INPUTS = ["71e7b6951b4ef829d5a93d31c0f6068f75ddd8b766eac815d10ef067a947af52",
          "2be0ccbd5a0819be4a713183e793ece4a520d64c6ccc274f5c15b7559a4f8324"]
ARMS = ("pair", "stale", "full", "free", "single", "erase", "offset", "sham", "shift",
        "values", "keys", "fresh_keys", "scan_pair")


def replay(agreement):
    require(set(agreement) == {"stale", "full", "free", "sham"}, "Missing replay")
    ok = True
    for name, row in agreement.items():
        require(all(type(row[k]) is int and 0 <= row[k] <= 768 for k in ("changed", "outside"))
                and isfinite(row["maximum"]) and row["maximum"] >= 0
                and (not row["outside"] or row["maximum"] > .0001), "Invalid comparison")
        if row["changed"] or (name != "sham" and row["outside"]):
            ok = False
    return ok


def assess(groups, effects, valid):
    require(set(groups) == set(ARMS) and set(effects) == set(ARMS)-{"pair"}, "Missing comparisons")
    wins = set()
    for name, change in effects.items():
        interval(change, groups["pair"]-groups[name])
        turnover(change, groups[name], groups["pair"])
        if change["gained"] == change["lost"] == 0:
            require(change["low"] == change["high"] == 0, "No turnover")
        if change["delta"] >= 5 and change["low"] > 0:
            wins.add(name)
    eligible = valid and groups["full"] >= 44
    high = eligible and groups["pair"] >= 44
    return dict(eligible=eligible, renewal=high and {"stale", "shift", "sham"} <= wins,
                second=high and {"single", "offset"} <= wins)


def check(row, ref):
    require(row["inputs"] == INPUTS and all(row[k] == ref[k] for k in (
        "seed", "cell", "mode", "endpoint", "model", "panel", "device", "torch", "batch")), "Changed source")
    require(row["cache_bytes"] == 786432, "Incorrect cache size")
    loc = row["locations"]
    require(0 <= loc["complete"] <= 48 and 16*loc["complete"] <= loc["ordered"] <= 720+loc["complete"]
            and all(loc["ordered"] <= loc[k] <= 768 for k in ("current", "previous"))
            and loc["current"]+loc["previous"]-loc["ordered"] <= 768
            and 0 <= loc["collisions"] <= 768, "Impossible locations")
    c = row["controls"]
    require(set(c) == {"scan", "blind", "own", "shifted", "constant", "diagonal"}
            and all(0 <= n <= 48 for n in c.values()), "Missing control")
    valid = replay(row["agreement"]) and c["scan"] == 48 and max(
        c[k] for k in ("blind", "own", "shifted", "constant")) <= 2
    scores = row["scores"]
    t = row["timing"]
    require(set(t) == {*ARMS, "locate", "write", "read", "setup"} and set(scores) == set(ARMS)
            and all(v > 0 and isfinite(v) for v in t.values())
            and isclose(t["pair"], t["locate"]+t["write"]+t["read"]), "Incomplete timing")
    require(sum(t[k] for k in ARMS)+t["setup"] <= row["inference_s"]
            and 0 < row["prepare_s"] <= row["probe_s"]-row["inference_s"]
            and row["probe_s"] <= row["total_s"] <= 3600, "Bad cost")
    for name, arm in scores.items():
        check_arm(arm, "free" if name == "free" else "cross", scores["free"])
        distinct, most = arm["distinct"], arm["most_common"]
        require(1 <= distinct <= 32 and most*distinct >= 768 and most+distinct <= 769, "Bad concentration")
        require(arm["seconds"] == t[name] and sum(arm["by_request"]) == arm["answers"], "Request mismatch")
        for k, total in zip(("key", "relation"), arm["by_request"], strict=True):
            both = arm["edits"][k]["both"]
            require(2*both <= total <= 192+both, "Unpaired request")
    for a, b in (("free", "full"), ("stale", "sham")):
        if row["agreement"][b]["changed"] or (a == "free" and row["agreement"][a]["changed"]):
            continue
        require(all(scores[a][k] == scores[b][k] for k in (
            "answers", "by_request", "stops", "edits", "groups", "distinct", "most_common")), "Replay mismatch")
    return assess({k: s["groups"] for k, s in scores.items()}, row["effects"], valid)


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
