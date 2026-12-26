"""Audit value crossings on frozen readers and all 16 executions per family."""

import argparse
import json
from math import isfinite
from pathlib import Path

from sss.records import file_sha256
from sss.suites.ascii_school.reader_crossing import ARMS, DONOR
from .audit_structured_replication import require
from .reader_binding import references
from .reader_exchange import interval


def check_arm(row, arm, free):
    n = 768
    correct, groups, source, given = (row[k] for k in ("answers", "groups", "sources_correct", "given_correct"))
    require(0 <= groups <= 48 and 16*groups <= correct <= 720+groups
            and correct <= row["stops"] <= n and isfinite(row["margin"]) and row["seconds"] > 0,
            "Wrong counts")
    require(source == free["sources_correct"] and source % 2 == 0
            and max(16*free["groups"], 2*free["answers"]-n) <= source <= free["answers"]
            and max(0, correct+source-n) <= given <= min(source, correct), "Source intersection")
    for k in ("own", "diagonal"):
        require(0 <= row[k] <= n and (not DONOR[arm] & 2 or row[k]+given <= n), "Source copying")
    edits = row["edits"]
    require(set(edits) == {"key", "relation", "payload", "order"}, "Missing axis")
    for name, edit in edits.items():
        size = 384 if name in ("order", "payload") else 192
        limit = size-edit["flips"] if name == "order" else edit["flips"]
        require(0 <= limit <= size and groups*(size//48) <= edit["both"] <= limit, "Impossible edit")
    for both in (edits["order"]["both"], edits["payload"]["both"],
                 edits["key"]["both"]+edits["relation"]["both"]):
        require(2*both <= correct <= 384+both, "Unpaired answers")


def check(r, ref):
    require(all(r[k] == ref[k] for k in ("seed", "cell", "mode", "endpoint", "model", "panel",
                                         "device", "batch", "torch"))
            and 0 < r["probe_s"] <= r["total_s"] <= 2700, "Reader mismatch")
    controls = r["controls"]
    require(set(controls) == {"scan", "own", "diagonal", "constant", "blind", "shifted"}
            and controls["scan"] == 48 and 0 <= controls["shifted"] <= 48
            and all(controls[k] == 0 for k in ("own", "diagonal", "constant", "blind")),
            "Bad source control")
    arms = r["scores"]
    require(set(arms) == set(ARMS) and sum(x["seconds"] for x in arms.values()) < r["probe_s"],
            "Incomplete crossing")
    free = arms["free"]
    for name, row in arms.items():
        check_arm(row, name, free)
    require(free["own"] == arms["sham"]["own"] == 768
            and all(free[k] == arms["sham"][k] for k in free if k not in ("seconds", "margin")),
            "Sham drift")
    if r["cell"].startswith("packet"):
        require(all(free[k] == arms["same"][k] for k in ("groups", "answers", "stops", "edits")),
                "Packet replay mismatch")
    effects = r["effects"]
    require(set(effects) == {"cross-offset", "cross-four", "same-cross"}, "Missing comparison")
    for k, v in effects.items():
        a, b = k.split("-")
        interval(v, arms[a]["groups"]-arms[b]["groups"])
    eligible = min(free["groups"], arms["same"]["groups"]) >= 44 and controls["shifted"] <= 2
    effect = effects["cross-offset"]
    passes = (eligible and min(arms[k]["groups"] for k in ("cross", "request")) >= 44
              and effect["delta"]*20 >= 48 and effect["low"] > 0)
    return dict(eligible=eligible, passes=passes)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--source", type=Path)
    a = p.parse_args()
    refs = references()
    if a.source:
        records = []
        for ref in refs:
            path = a.source/'{seed}-{cell}-{mode}.json'.format(**ref)
            require(path.stat().st_size <= 4_000_000, "Oversize measurement")
            record = json.loads(path.read_bytes())
            check(record, ref)
            records.append(record)
        with a.path.open("x") as out:
            print(json.dumps(records, allow_nan=False, separators=(",", ":")), file=out)
    for r, ref in zip(json.loads(a.path.read_bytes()), refs, strict=True):
        print(r["seed"], r["cell"], r["mode"], check(r, ref), [r["scores"][k]["groups"] for k in ARMS])
    print(file_sha256(a.path))


if __name__ == "__main__":
    main()
