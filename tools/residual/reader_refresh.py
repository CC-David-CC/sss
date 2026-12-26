"""Match isolated writes to the all-stale and all-recomputed crossing endpoints."""

import argparse
import json
from pathlib import Path

from sss.records import file_sha256
from .audit_structured_replication import require
from .reader_binding import references
from .reader_crossing import check as prior, check_arm
from .reader_exchange import ROOT, interval, turnover

PAIRS = ("predicted-cross", "predicted-shift", "predicted-header", "predicted-old",
         "recipient-donor", "recipient-third", "pair-recipient", "pair-placebo")


def identical(a, b):
    return all(a[k] == b[k] for k in ("answers", "groups", "stops", "own", "diagonal",
                                        "sources_correct", "given_correct", "edits"))


def effects(scores, changes, eligible):
    require(set(changes) == set(PAIRS), "Missing refresh contrast")
    passing = []
    for name in PAIRS:
        a, b = name.split("-")
        x, y = scores[a]["groups"], scores[b]["groups"]
        record = changes[name]
        interval(record, x-y)
        turnover(record, y, x)
        passing.append(x-y >= 3 and record["low"] > 0)
    return dict(eligible=eligible,
                learned=eligible and scores["predicted"]["groups"] >= 44 and all(passing[:4]),
                oracle=eligible and scores["recipient"]["groups"] >= 44 and all(passing[4:6]),
                interference=eligible and all(passing[6:]))


def check(r, ref, eligible):
    require(all(r[k] == ref[k] for k in ("seed", "cell", "mode", "endpoint", "model", "panel",
                                         "device", "batch", "torch"))
            and r["cell"].startswith("packet") and 0 < r["probe_s"] <= r["total_s"] <= 2700,
            "Wrong checkpoint")
    scores = r["scores"]
    require(set(scores) == {"free", "cross", "same", *(k for s in PAIRS for k in s.split("-"))}
            and 0 < r["selection_s"] < r["probe_s"]-sum(x["seconds"] for x in scores.values()),
            "Incomplete measurement")
    require(0 <= r["located"] <= 48 and 16*r["located"] <= r["top"] <= 720+r["located"],
            "Invalid location count")
    for arm, row in scores.items():
        check_arm(row, "free" if arm == "free" else "cross", scores["free"])
    for k in ("free", "cross", "same"):
        require(identical(scores[k], ref["scores"][k]), "Replay changed")
    require(identical(scores["header"], scores["cross"]), "Stale sham changed")
    if r["top"] == 768:
        require(identical(scores["predicted"], scores["recipient"]), "Same indices gave different answers")
    return effects(scores, r["changes"], eligible)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--source", type=Path)
    a = p.parse_args()
    prior_rows = json.loads((ROOT/"crossing1.json").read_bytes())
    refs = [(r, prior(r, origin)["eligible"]) for r, origin in zip(prior_rows, references(), strict=True)
            if origin["cell"].startswith("packet")]
    if a.source:
        rows = []
        for ref, eligible in refs:
            path = a.source/'{seed}-{cell}-{mode}.json'.format(**ref)
            require(path.stat().st_size <= 4_000_000, "Oversize result")
            row = json.loads(path.read_bytes())
            check(row, ref, eligible)
            rows.append(row)
        with a.path.open("x") as f:
            print(json.dumps(rows, allow_nan=False, separators=(",", ":")), file=f)
    for row, (ref, eligible) in zip(json.loads(a.path.read_bytes()), refs, strict=True):
        print(row["cell"], row["mode"], check(row, ref, eligible),
              {k: v["groups"] for k, v in row["scores"].items()})
    print(file_sha256(a.path))


if __name__ == "__main__":
    main()
