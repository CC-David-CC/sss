"""Audit fresh content and path use, retaining only paired aggregate contrasts."""

import argparse
import json
from math import isfinite
from pathlib import Path
from random import Random

from sss.records import file_sha256
from .audit_structured_replication import behavior, require
from .reader_chain import check_execution
from .structured_rebinding import ARMS, BRANCHES, audit, parents, schedule

PANEL = "5297f7842d396c23c6673fa6c370a525bf5c0c25f8a031a54ef98785d3512315"
BLOCKS = ("1171141ff2236a1eadebeb53be45a27af59b03ecd261f31b727f07a577e5fd2e",
          "805b66a84fa6ce4b0b6cd34be799077ddd155b1ec3f6d5dc8ada0e810a381eb6")


def contrast(a, b):
    require(len(a) == len(b) == 96 and set(a+b) <= {0, 1}, "Expected 96 binary outcomes")
    diffs = [x-y for x, y in zip(a, b)]
    rng = Random(7682)
    draws = sorted(sum(rng.choices(diffs, k=96)) for _ in range(2000))
    return dict(delta=sum(diffs), low=draws[49], high=draws[1949], gained=diffs.count(1),
                lost=diffs.count(-1), shared=sum(a)-diffs.count(1))


def reduce(source):
    rows, masks = [], {}
    for b, a in schedule(8):
        path = source/f"{b}-{a}.json"
        require(path.stat().st_size <= 5_000_000, "Oversize evidence")
        row = json.loads(path.read_bytes())
        r = row["single"]
        masks[b, a] = groups = r.pop("groups")
        original = r.pop("correct")
        require(len(original) == 96 and set(original) <= {0, 1}
                and all(g <= c for g, c in zip(groups, original, strict=True))
                and (sum(groups), sum(original)) == tuple(r["stages"][-1][k] for k in ("groups", "exact")),
                "Changed assessment masks")
        rows.append(row)
    effects = {b: {a: contrast(masks[b, a], masks[b, "replay"]) for a in ARMS[1:]} for b in BRANCHES}
    return dict(rows=rows, effects=effects)


def single(r):
    require("groups" not in r and "correct" not in r and len(r["stages"]) == 4
            and 0 <= r["trace_groups"] <= r["trace"] <= 96, "Wrong single-call record")
    for s in r["stages"]:
        behavior(s, 96, False)
        require(0 <= s["top_row"] <= 96 and 0 <= s["support_mass"] <= 1.000001
                and isfinite(s["loss"]) and s["loss"] >= 0, "Invalid stage")
        for e in s["edits"].values():
            require(e["both"] >= s["exact"]+e["correct"]-96
                    and all(isfinite(x) for x in e.values()), "Invalid edit")
    c = r["controls"]
    require(set(c) == {"oracle", "dynamic_wrong", "constant", "permutation"}
            and set(r["negative"]) == {"blind", "permuted"}
            and set(r["patches"]) == {"closed", "uniform", "support", "wrong"}, "Wrong controls")
    for item in (*c.values(), *r["negative"].values()):
        behavior(item, 96, False)
    for p in r["patches"].values():
        n = s["exact"]
        require(0 <= p["rescued"] <= 96-n and 0 <= p["lost"] <= n
                and p["exact"] == n+p["rescued"]-p["lost"], "Bad rescue")
    return (c["oracle"]["groups"] == 96 and r["negative"]["blind"]["unique"] == 1
            and max(v["groups"] for k, v in (c | r["negative"]).items() if k != "oracle") <= 4)


def reuse(block):
    last = block["rows"][-1]
    wrong = max(last["controls"][k]["strict"] for k in ("shift", "shuffle", "zero"))
    return last["strict_path"] >= 519 and last["strict_path"]-wrong >= 29


def compare(delta, x, y):
    common = delta["shared"]
    require(max(0, x+y-96) <= common <= min(x, y) and delta["gained"] == x-common
            and delta["lost"] == y-common and delta["delta"] == x-y
            and -96 <= delta["low"] <= delta["high"] <= 96, "Invalid paired change")
    return x >= 87 and x-y >= 5 and delta["low"] > 0


def check(data, refs, pin):
    checks, counts, paths = {}, {}, {}
    for (b, a), row in zip(schedule(8), data["rows"], strict=True):
        src = refs[b][a]
        require((row["branch"], row["intervention"], row["model"], row["endpoint"]) ==
                (b, a, src["rows"][-1]["model"], src["receipt"]["sha256"])
                and row["parent"] == pin and row["panel"] == PANEL and row["torch"] == src["torch"]
                and row["device"] == "cuda" and row["batch"] == 8 and row["peak"] > 0, "Wrong endpoint")
        times = [row[k] for k in ("prep_s", "load_s", "single_s")]
        checks[b, a] = single(row["single"])
        counts[b, a] = row["single"]["stages"][-1]["groups"]
        for block, key in zip(row["blocks"], BLOCKS, strict=True):
            require(block["calls"] == key, "Changed calls")
            check_execution(block, 2304)
            times.extend([block["read_s"], block["compose_s"]])
        require(min(times) > 0 and sum(times) <= row["elapsed"] <= 900, "Wrong timing")
        paths[b, a] = checks[b, a] and all(map(reuse, row["blocks"]))
    require(set(data["effects"]) == set(BRANCHES), "Incomplete comparison")
    leads = {}
    for b, effects in data["effects"].items():
        require(set(effects) == set(ARMS[1:]), "Missing contrast")
        for a, delta in effects.items():
            ok = compare(delta, counts[b, a], counts[b, "replay"])
            leads[b, a] = ok and checks[b, a] and checks[b, "replay"]
    return dict(order=all(leads[b, "order"] for b in BRANCHES),
                controls=checks, contrasts=leads, reuse=paths)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("aggregate", type=Path)
    p.add_argument("path", type=Path)
    p.add_argument("--source", type=Path)
    a = p.parse_args()
    refs = audit(json.loads(a.aggregate.read_bytes()), parents())
    pin = file_sha256(a.aggregate)
    if a.source:
        result = reduce(a.source)
        check(result, refs, pin)
        with a.path.open("x") as f:
            print(json.dumps(result, allow_nan=False, separators=(",", ":")), file=f)
    print(check(json.loads(a.path.read_bytes()), refs, pin))
    print(file_sha256(a.path))


if __name__ == "__main__":
    main()
