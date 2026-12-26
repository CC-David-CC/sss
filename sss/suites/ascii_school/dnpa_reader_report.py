"""Release aggregate reader outcomes only after checking all private receipts."""

import argparse
import json
from pathlib import Path
from random import Random
from statistics import mean

from sss.records import digest
from .dnpa_comparison import paired
from .dnpa_generalization import panel_ids
from .dnpa_readers import reader_panels

ARMS = ("ready", "exact", "delayed", "whole", "edge", "shuffled", "edge24",
        "native", "native_shuffled", "uniform")
SEEDS = (6201, 6202, 6203)
STEPS = (0, 24, 48, 96, 192)


def schedule(seed):
    rng = Random(f"dnpa-schedule-v1/{seed}")
    indices = []
    for _ in range(4):
        epoch = rng.sample(range(1536), 1536)
        indices.extend(epoch[i:i+32] for i in range(0, 1536, 32))
    return indices


def summarize(log, name, order, arm):
    events = log["events"]
    if log["execution"] != name or log["packets"] != order or len(events) != len(order):
        raise ValueError("Wrong execution")
    for i, e in enumerate(events):
        roles = ("first", "second")[::1 if i % 2 == 0 else -1]
        if ((e["ready"], e["pending"]) != roles or e["version"] != i
                or e["early"] != (arm not in ("exact", "delayed"))
                or not 0 <= e["ready_s"] <= e["release_s"] < e["feedback_s"] <= e["end_s"]
                or len(e["rows"]) != 32 or any(len(x) != 9 for x in e["rows"])):
            raise ValueError("Invalid feedback record")
    times = {k: mean(e[k] for e in events) for k in ("ready_s", "prediction_s", "feedback_s", "end_s")}
    times["release_s"] = mean(e["release_s"] for e in events) if events[0]["early"] else None
    times["lead_s"] = mean(e["feedback_s"] - e["release_s"] for e in events) if events[0]["early"] else None
    times["late_nll"] = mean(x[1] for e in events for x in e["rows"])
    times["ready_nll"] = mean(x[0] for e in events for x in e["rows"])
    return times


def collect(root, seed, arm, ids):
    name = f"{seed}-{arm}"
    path = root / name
    record = json.loads((path / "replay.json").read_text())
    curve = record["training"]
    spec = curve["spec"]
    rows = record["observations"]
    order = schedule(seed)
    if (spec["seed"] != seed or spec["arm"] != arm or spec["panels"] != ids
            or spec["order"] != digest(order)):
        raise ValueError("Changed contract")
    log = json.loads((path / "events.json").read_text())
    times = summarize(log, name, order, arm)
    for t, row, step in zip(curve["rows"], rows, STEPS, strict=True):
        if (t["step"] != step or row["step"] != step or row["count"] != 384
                or sum(row["by_hop"]) != row["correct"] or len(row["edits"]) != 8):
            raise ValueError("Incomplete result")
        for unit, n, label in (("groups", 192, "all_correct"), ("answers", 384, "correct")):
            mask = row[unit + "_mask"]
            if (len(mask) != n or sum(mask) != row[label]
                    or any(type(x) is not int or x not in (0, 1) for x in mask)):
                raise ValueError("Invalid mask")
        if any(flag and not all(row["answers_mask"][2*i:2*i+2]) for i, flag in enumerate(row["groups_mask"])):
            raise ValueError("Group mismatch")
    result = dict(spec=spec, times=times, train_s=curve["wall_s"], peak=curve["peak"],
                  probe_s=sum(x["probe_s"] for x in rows))
    masks = {}
    for unit in ("groups", "answers"):
        a, b, c = (rows[i][unit + "_mask"] for i in (0, 3, 4))
        kept = [int(not x and y and z) for x, y, z in zip(a, b, c, strict=True)]
        result[unit] = sum(c)
        result["kept_" + unit] = sum(kept)
        result[unit + "_per_s"] = sum(kept) / (result["train_s"] + result["probe_s"])
        masks[unit] = kept
    public = []
    fields = ("step", "count", "correct", "both", "by_hop", "nll", "routes", "checks",
              "passes", "controls", "edits", "all_correct", "rank", "pending", "branch", "probe_s")
    for t, row in zip(curve["rows"], rows, strict=True):
        public.append(dict(arm=arm, seed=seed, training=t, heldout={k: row[k] for k in fields}))
    return result, public, masks["groups"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    ids = panel_ids(reader_panels())
    runs = {(a, s): collect(args.root, s, a, ids) for s in SEEDS for a in ARMS}
    for s in SEEDS:
        starts = {(runs[a, s][0]["spec"]["parent"], runs[a, s][1][0]["training"]["student"],
                   runs[a, s][1][0]["training"]["predictor"]) for a in ARMS}
        if len(starts) != 1:
            raise ValueError("Mismatched initial states")
    results = {a: [runs[a, s][0] for s in SEEDS] for a in ARMS}
    effects = {}
    for a, b in ([(a, "ready") for a in ARMS[1:]] + [("edge", "shuffled"), ("edge", "edge24"),
                                                    ("native", "native_shuffled"), ("native", "uniform")]):
        effects[a + "-" + b] = paired([[x - y for x, y in zip(runs[a, s][2], runs[b, s][2], strict=True)]
                                       for s in SEEDS])
    args.out.mkdir()
    with (args.out / "summary.json").open("x") as out:
        json.dump(dict(results=results, effects=effects), out, indent=2, allow_nan=False)
        out.write("\n")
    with (args.out / "curves.jsonl").open("x") as out:
        for _, rows, _ in runs.values():
            for row in rows:
                out.write(json.dumps(row, separators=(",", ":"), allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
