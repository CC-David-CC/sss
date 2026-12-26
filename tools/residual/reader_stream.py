"""Audit repeated cache updates and distinguish transient from retained success."""

import argparse
import json
from math import isfinite
from pathlib import Path

from sss.records import file_sha256
from .audit_structured_replication import require
from .reader_binding import references
from .reader_exchange import interval, turnover

PINS = ["b7d2a9cce4534e2077088d665dfa281834a06708b9fc02e975922e92a5649679",
        "a458e6497551f0ba9502e6a5de3baa0d99b3d6725dd0126a1ca9a1c6b07df27f"]
SPARSE = ("pair", "single", "erase", "shift", "offset", "clean")
ARMS = (*SPARSE, "full")
PAIRS = dict(adjacent=6144, order=3072, payload=3072, history=1536, key=768, relation=768)


def counts(seq, n, cap):
    require(len(seq) == n and all(type(x) is int and 0 <= x <= cap for x in seq), "Bad count vector")


def score(row, full, initial):
    by, blocks = row["by_step"], row["blocks"]
    counts(by, 16, 384)
    counts(blocks, 4, 48)
    counts(row["disagreed"], 16, 384)
    require(sum(by) == row["answers"] <= row["stops"] <= 6144 and isfinite(row["margin"]), "Bad total")
    distinct, most = row["distinct"], row["most_common"]
    require(1 <= distinct <= 32 and most*distinct >= 6144 and most+distinct <= 6145, "Concentration")
    require(all(abs(a-b) <= c <= min(384, 768-a-b) for a, b, c in zip(
        by, full["by_step"], row["disagreed"], strict=True)), "Impossible disagreements")
    for i, n in enumerate(blocks):
        step = by[i*4:i*4+4]
        require(min(step) >= 8*n and sum(step) <= 48*31+n, "Impossible complete blocks")
    for a, b, c in zip(blocks[:-1], blocks[1:], row["transitions"], strict=True):
        turnover(c, a, b)
    held = [t["retained"] for t in row["transitions"]]
    require(max(0, sum(held)-blocks[1]-blocks[2]) <= row["episode"] <= min(held), "Episode count")
    edits = row["edits"]
    require(set(edits) == set(PAIRS), "Missing contrasts")
    for key, total in PAIRS.items():
        rec = edits[key]
        valid = total-rec["flips"] if key in ("order", "history") else rec["flips"]
        require(rec["n"] == total and 0 <= rec["both"] <= valid <= total, "Impossible contrast")
        if key in ("order", "payload"):
            census = sum(by)
        elif key == "history":
            census = sum(v for j, v in enumerate(by) if j % 4 >= 2)
        elif key == "adjacent":
            census = initial+2*sum(by)-by[-1]
        else:
            continue
        require(2*rec["both"] <= census <= rec["both"]+total, "Contrast total")
    both = edits["key"]["both"]+edits["relation"]["both"]
    returns = sum(by[2::4])+sum(by[3::4])
    require(2*both <= returns <= both+1536 and both <= edits["adjacent"]["both"]
            and edits["key"]["flips"]+edits["relation"]["flips"] <= edits["adjacent"]["flips"],
            "Return totals")
    return held[-1]


def decide(retained, changes, controls):
    require(set(retained) == set(ARMS) and set(changes) == set(SPARSE[1:]) | {"full"}, "Missing arm")
    wins = set()
    for name, c in changes.items():
        interval(c, retained["pair"]-retained[name])
        turnover(c, retained[name], retained["pair"])
        if c["gained"] == c["lost"] == 0:
            require(c["low"] == c["high"] == 0, "Unexpected interval")
        if c["delta"] >= 5 and c["low"] > 0:
            wins.add(name)
    eligible = controls and retained["full"] >= 44
    good = eligible and retained["pair"] >= 44
    clean = changes["clean"]
    return dict(eligible=eligible, reuse=good and "shift" in wins,
                second=good and {"single", "offset"} <= wins,
                damage=eligible and clean["delta"] <= -5 and clean["high"] < 0)



def check(row, ref):
    require(row["inputs"] == PINS and all(row[k] == ref[k] for k in (
        "seed", "cell", "mode", "endpoint", "model", "panel", "device", "torch", "batch")), "Changed source")
    require(set(row["scores"]) == set(ARMS) and 0 <= row["initial"] <= 384, "Incomplete answers")
    t = row["timing"]
    names = {k+suffix for k in SPARSE for suffix in ("_write", "_read")}
    require(set(t) == names | {"selector", "setup", "replay", "full", "diagnosis"}
            and all(isfinite(v) and v > 0 for v in t.values())
            and sum(t.values()) <= row["inference_s"] and row["prepare_s"] > 0
            and row["inference_s"]+row["prepare_s"] <= row["probe_s"] <= row["total_s"] <= 3600,
            "Inconsistent costs")
    c = row["controls"]
    require(set(c) == {"scan", "blind", "constant", "previous", "shifted"}
            and all(0 <= x <= 48 for x in c.values()), "Controls")
    replay = row["agreement"]
    counts([replay["outside"], replay["changed"]], 2, 6528)
    require(isfinite(replay["maximum"]) and replay["maximum"] >= 0, "Missing agreement")
    valid = (c["scan"] == 48 and max(v for k, v in c.items() if k != "scan") <= 2
             and replay["outside"] == replay["changed"] == 0)
    loc = row["locations"]
    for k in ("current", "previous", "both"):
        counts(loc[k], 16, 384)
    for a, b, d in zip(loc["current"], loc["previous"], loc["both"], strict=True):
        require(max(0, a+b-384) <= d <= min(a, b), "Bad address intersection")
    require(set(row["drift"]) == set(SPARSE), "Missing drift")
    for values in row["drift"].values():
        counts(values, 16, 9216)
    scores = row["scores"]
    full = scores["full"]
    require(sum(full["disagreed"]) == 0 and row["drift"]["pair"][0] == row["drift"]["clean"][0]
            and all(scores["pair"][k][0] == scores["clean"][k][0] for k in ("by_step", "disagreed")),
            "Reset changed the first step")
    held = {k: score(s, full, row["initial"]) for k, s in scores.items()}
    return decide(held, row["effects"], valid)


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
        print(row["cell"], row["mode"], check(row, ref), [row["scores"][k]["transitions"][-1]["retained"] for k in ARMS])
    print(file_sha256(a.path))


if __name__ == "__main__":
    main()
