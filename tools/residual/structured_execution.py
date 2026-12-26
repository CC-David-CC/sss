"""Check the independent CPU loader and assessment replays against both training histories."""

import argparse
import json
from math import isfinite
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.structured_schedule import indices
from .audit_structured_replication import require
from .reader_chain import sources
from .structured_wave import VALIDATION

ROOT = Path(__file__).resolve().parents[2]/"docs/residual/structured-teaching"
SEEDS = (7310, 7311)


def training(row, initial):
    require(row["device"] == "cpu" and 0 < row["total_s"] <= 1200, "Wrong stack or cost")
    differences = []
    by_seed = {}
    for cell, (s, t) in zip(row["cells"], ((a, b) for a in SEEDS for b in SEEDS), strict=True):
        arms = cell["arms"]
        require((cell["seed"], cell["order"]) == (s, t) and cell["permutation"] == digest(indices(t, False))
                and set(arms) == {"indexed", "packed", "clean", "replay"}, "Incorrect cell")
        require(arms["indexed"] == arms["replay"], "Duplicate changed")
        for name, arm in arms.items():
            require(arm["initial"] == initial[s] and arm["stride"] == [100 if name == "packed" else 99, 1]
                    and len(arm["rows"]) == 2, "Changed loader")
            for sample in arm["rows"]:
                require(all(len(sample[k]) == 64 and len(bytes.fromhex(sample[k])) == 32
                            for k in ("model", "moments")), "Invalid digest")
                require(len(sample["losses"]) == 3 and all(isfinite(x) and x >= 0 for x in sample["losses"]),
                        "Invalid objective")
            if arm["rows"] != arms["indexed"]["rows"]:
                differences.append((s, t, name))
        models = [v["model"] for v in arms["indexed"]["rows"]]
        require(len(set(models+[initial[s]])) == 3, "Unchanged learner")
        if s in by_seed:
            require(all(x != y for x, y in zip(models, by_seed[s], strict=True)), "Order control failed")
        by_seed[s] = models
    return differences


def frozen(row, source):
    ref = source["design"]
    require(row["panel"] == ref["validation"] == VALIDATION and row["device"] == "cpu"
            and row["model"] == source["rows"][-1]["model"] and row["endpoint"] == source["endpoint"]
            and all(row[k] == ref[k] for k in ("seed", "mode", "cell"))
            and 0 < row["probe_s"] <= row["total_s"] <= 1200 and row["replay"] is True, "Wrong replay")
    require(row["scan"] == row["controls"]["oracle"] == 48
            and max(row["controls"][k] for k in ("constant", "dynamic_wrong", "permutation")) <= 2,
            "Broken controls")
    a, b = row["small"], row["large"]
    for arm in (a, b):
        require(arm["count"] == 48 and arm["groups"] == arm["common"]["complete"]
                and 0 <= arm["groups"] <= arm["exact"] <= arm["stop"] <= 48, "Bad group counts")
        for k in ("native", "helper", "symbol", "margin"):
            require(len(arm[k]) == 4 and all(isfinite(x) and (k == "margin" or 0 <= x <= 384)
                                             for x in arm[k]), "Missing stage")
    require(0 <= row["lost"] <= a["groups"] and 0 <= row["gained"] <= 48-a["groups"]
            and a["groups"]+row["gained"]-row["lost"] == b["groups"], "Invalid turnover")
    d = row["difference"]
    for k in ("native", "helper", "symbol", "stop"):
        maxima, counts = d[k]["maximum"], d[k]["changed"]
        if k == "stop":
            maxima, counts = [maxima], [counts]
        require(len(maxima) == len(counts) == (1 if k == "stop" else 4)
                and all(0 <= v <= 384 and isfinite(m) and m >= 0 and (m > 0 or v == 0)
                        for v, m in zip(counts, maxima)), "Invalid change counts")
        if k != "stop":
            require(all(abs(x-y) <= v for x, y, v in zip(a[k], b[k], counts)), "Unexplained shift")
    if not (d["symbol"]["changed"][-1] or d["stop"]["changed"]):
        require(not row["lost"] and not row["gained"] and all(a[k] == b[k] for k in
                ("exact", "groups", "stop", "edits", "common", "unique")), "Changed answer scores")
    return a["groups"], b["groups"]


def audit(data):
    ref = [sources(n)[0] for n in (1, 3)]
    runs = map(json.loads, (ROOT/"full-tuning/runs.jsonl").read_bytes().splitlines())
    start, = (r for r in runs if r["branch"] == "continue")
    train = data["training"]
    differences = training(train, {7310: start["initial"], 7311: ref[0]["design"]["initial"]})
    require(set(data) == {"training", "repeat", "new"} and
            all(data[k]["torch"] == train["torch"] for k in data), "Wrong execution")
    counts = [frozen(data[k], r) for k, r in zip(("repeat", "new"), ref, strict=True)]
    return dict(differences=differences, counts=counts, anchors=min(counts[0]) >= 44 and max(counts[1]) <= 2)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--source", type=Path)
    args = parser.parse_args()
    if args.source:
        data = {k: json.loads((args.source/f"{k}.json").read_bytes()) for k in ("training", "repeat", "new")}
        audit(data)
        with args.path.open("x") as f:
            print(json.dumps(data, allow_nan=False, separators=(",", ":")), file=f)
    print(audit(json.loads(args.path.read_bytes())), file_sha256(args.path))


if __name__ == "__main__":
    main()
