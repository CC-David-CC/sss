"""Audit both predicted addresses independently of the final answer."""

import argparse
import json
from pathlib import Path

from sss.records import file_sha256
from sss.suites.ascii_school.reader_retarget import ARMS, SELECTORS, comparisons, panel
from sss.suites.ascii_school.structured_replication import fingerprint
from .audit_structured_replication import require
from .reader_binding import references
from .reader_crossing import check_arm
from .reader_exchange import interval, turnover
from .reader_refresh import identical


def locations(loc):
    a, b, together, either, collisions, families = (
        loc[k] for k in ("current", "previous", "ordered", "unordered", "collisions", "complete"))
    require(0 <= a <= 768 and 0 <= b <= 768 and 0 <= collisions <= 768 and collisions % 2 == 0
            and abs(a-b) <= collisions and max(0, a+b-768) <= together <= min(a, b)
            and together <= either <= together+768-max(a, b)
            and 0 <= families <= 48 and 16*families <= together <= 720+families,
            "Impossible address counts")


def assess(scores, changes, eligible):
    require(set(changes) == {a+"-"+b for a, b in comparisons()}, "Wrong contrasts")
    passed = {}
    for a, b in comparisons():
        r = changes[a+"-"+b]
        x, y = (scores[k]["groups"] for k in (a, b))
        interval(r, x-y)
        turnover(r, y, x)
        passed[a, b] = eligible and x >= 44 and x-y >= 3 and r["low"] > 0
    result = dict(eligible=eligible, oracle=all(passed["pair", k] for k in ("cross", "recipient", "placebo")))
    for s in SELECTORS:
        result[s+"_single"] = all(passed[s+"_single", k] for k in ("cross", s+"_shift"))
        result[s+"_dual"] = result["oracle"] and all(
            passed[s+"_dual", k] for k in ("cross", s+"_single", s+"_offset"))
    return result


def check(r, ref, fresh):
    require(all(r[k] == ref[k] for k in ("seed", "cell", "mode", "endpoint", "model", "panel",
                                         "device", "batch", "torch"))
            and r["cell"].startswith("packet") and r["fresh"] == fresh != r["panel"]
            and 0 < r["probe_s"] <= r["total_s"] <= 2700, "Wrong reader")
    c = r["controls"]
    require(set(c) == {"scan", "own", "diagonal", "constant", "blind", "shifted"}
            and all(0 <= n <= 48 for n in c.values()), "Bad controls")
    scores = r["scores"]
    require(set(scores) == set(ARMS) and set(r["locations"]) == set(SELECTORS)
            and 0 < r["selection_s"] < r["probe_s"]-sum(x["seconds"] for x in scores.values()),
            "Missing intervention")
    for arm, row in scores.items():
        check_arm(row, "free" if arm == "free" else "cross", scores["free"])
    require(all(scores["free"][k] == scores["same"][k] for k in ("groups", "answers", "stops", "edits"))
            and scores["free"]["own"] == 768, "Changed replay")
    for s, loc in r["locations"].items():
        locations(loc)
        require(identical(scores[s+"_stale"], scores["cross"]), "Stale sham failed")
        if loc["current"] == 768:
            require(identical(scores[s+"_single"], scores["recipient"]), "Wrong single")
        if loc["unordered"] == 768:
            require(identical(scores[s+"_dual"], scores["pair"]), "Wrong pair")
    ok = c["scan"] == 48 and max(n for k, n in c.items() if k != "scan") <= 2
    return assess(scores, r["changes"], ok and scores["free"]["groups"] >= 44)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--source", type=Path)
    a = p.parse_args()
    refs = [r for r in references() if r["cell"].startswith("packet")]
    fresh = fingerprint(panel())
    if a.source:
        rows = []
        for ref in refs:
            path = a.source/'{seed}-{cell}-{mode}.json'.format(**ref)
            require(path.stat().st_size <= 4_000_000, "Oversize report")
            record = json.loads(path.read_bytes())
            check(record, ref, fresh)
            rows.append(record)
        with a.path.open("x") as f:
            print(json.dumps(rows, allow_nan=False, separators=(",", ":")), file=f)
    for row, ref in zip(json.loads(a.path.read_bytes()), refs, strict=True):
        print(row["cell"], row["mode"], check(row, ref, fresh),
              {k: v["groups"] for k, v in row["scores"].items()})
    print(file_sha256(a.path))


if __name__ == "__main__":
    main()
