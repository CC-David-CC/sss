"""Validate and reduce the fixed-practice pilot without releasing individual answers."""

import argparse
import json
from math import isfinite
from pathlib import Path
from random import Random

from sss.records import digest
from .structured_smoke import ROOT as SMOKE, turnover, verify as check_smoke
from .audit_structured_calibration import check_stage, audit as calibration

ROOT = SMOKE.parent / "full-tuning"
BRANCHES = ("continue", "full_ft", "loss_only", "restart_taught")
STEPS = (0, 96, 384, 768, 1152, 1536, 2304, 3072, 4608, 6144, 9216, 12288)
CONTROL = {"oracle", "constant", "dynamic_wrong", "permutation", "permuted", "blind"}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def first(rows, passed, readings=1):
    """First observed qualifying point, optionally requiring adjacent confirmations."""
    if readings < 1:
        raise ValueError("Invalid confirmation count")
    for i in range(len(rows)-readings+1):
        if all(passed(r) for r in rows[i:i+readings]):
            return rows[i]["step"]
    return None


def milestones(rows):
    def fit(r):
        return 100*r["fit"] >= 95*768

    def transfer(r):
        return (r["groups"] >= 24 and
                r["groups"]-max(r["controls"][k]["groups"] for k in ("blind", "permuted")) >= 3)

    mark = first(rows, lambda r: fit(r) and r["exact"] <= 8)
    later = [r for r in rows if mark is not None and r["step"] > mark]
    return dict(first_group=first(rows, lambda r: r["groups"] > 0),
                first_fit=first(rows, fit), sustained_fit=first(rows, fit, 2),
                first_transfer=first(rows, transfer), sustained_transfer=first(rows, transfer, 2),
                high_fit_low_validation=mark, delayed_candidate=first(later, transfer, 2))


def compact(row, old):
    stages = row["stages"]
    final = stages[-1]
    keep = ("step", "model", "practice", "fit", "trace", "trace_groups", "taught", "train_s",
            "elapsed", "peak", "patches")
    item = {k: row[k] for k in keep}
    item.update({k: final[k] for k in ("exact", "groups", "unique", "stop", "top_row", "loss",
                                         "edits", "support_mass")})
    item["stages"] = [{k: s[k] for k in ("exact", "groups", "top_row", "loss")} for s in stages]
    for mask, key in (("correct", "exact"), ("groups", "groups")):
        change = turnover((old or row)[mask], row[mask])
        require(change["retained"]+change["gained"] == item[key], "Pass mask mismatch")
        if old:
            item[key+"_change"] = change
    all_checks = {**row["controls"], **row["negative"]}
    item["controls"] = {k: {field: c[field] for field in ("exact", "groups", "unique")}
                        for k, c in all_checks.items()}
    item["wrong_flips"] = all_checks["dynamic_wrong"]["edits"]["needed"]["flips"]
    return item


def read(path):
    lines = path.read_bytes().splitlines()
    head = json.loads(lines[0])
    rows = list(map(json.loads, lines[1:]))
    return head, rows


def comparable(row):
    return {k: v for k, v in row.items() if k not in ("train_s", "elapsed", "peak")}


def reduce_run(path):
    head, rows = read(path)
    require(len(rows) == len(STEPS), "Incomplete run")
    result = {k: head[k] for k in ("branch", "seed", "records", "parameters", "initial", "restart",
                                    "validation", "order", "practice", "train_tokens", "torch")}
    result["rows"] = [compact(r, rows[i-1] if i else None) for i, r in enumerate(rows)]
    result["milestones"] = milestones(result["rows"])
    return result


def reduce_all(paths, interrupted):
    results = [reduce_run(path) for path in paths]
    head, partial = read(interrupted)
    new, replay = read(paths[0])
    require(head == new and head["branch"] == "continue" and len(partial) == len(STEPS)-1,
            "Unexpected interrupted attempt")
    for a, b in zip(partial, replay[:len(partial)], strict=True):
        require(comparable(a) == comparable(b), "Interrupted trajectory differed on replay")
    results[0]["interruption"] = dict(verified_steps=[r["step"] for r in partial],
                                       elapsed_at_last_reading=partial[-1]["elapsed"])
    return verify(results)


def check_row(row, old, branch):
    check_stage(row)
    t = row["step"]
    require(row["taught"] == (t <= 768 or branch in ("continue", "restart_taught")),
            "Unexpected objective")
    require(0 <= row["fit"] <= 768 and 0 <= row["trace_groups"] <= row["trace"] <= 48,
            "Impossible task counts")
    require(len(row["stages"]) == 4 and all(row["stages"][-1][k] == row[k]
            for k in ("exact", "groups", "top_row", "loss")), "Stage mismatch")
    require(row["elapsed"] >= row["train_s"] >= 0 and row["peak"] > 0 and isfinite(row["loss"]),
            "Invalid resource or loss measurement")
    controls = row["controls"]
    require(set(controls) == CONTROL and controls["oracle"]["groups"] == 48
            and controls["blind"]["unique"] == 1 and row["wrong_flips"] == 48
            and not any(controls[k]["groups"] for k in ("blind", "constant", "dynamic_wrong"))
            and all(0 <= c["groups"] <= c["exact"] <= 48 for c in controls.values()),
            "Invalid control")
    require(set(row["patches"]) == {"wrong", "support", "closed", "uniform"}, "Missing intervention")
    for patch in row["patches"].values():
        require(patch["exact"] == row["exact"]+patch["rescued"]-patch["lost"]
                and 0 <= patch["lost"] <= row["exact"] and 0 <= patch["rescued"] <= 48-row["exact"],
                "Unpaired patch")
    if old:
        require(row["train_s"] > old["train_s"] and len(row["practice"]) == 3
                and all(isfinite(x) for x in row["practice"]), "Missing training interval")
        for key in ("exact", "groups"):
            effect = row[key+"_change"]
            require(effect["retained"]+effect["lost"] == old[key]
                    and effect["retained"]+effect["gained"] == row[key] and min(effect.values()) >= 0,
                    "Inconsistent endpoint turnover")


def verify(runs):
    require([d["branch"] for d in runs] == list(BRANCHES), "Missing or reordered branches")
    for cell in check_smoke(json.loads(SMOKE.read_bytes())):
        if cell["cell"].endswith("_copy"):
            s = cell["rounds"][-1]["stages"][-1]
            require(s["exact"] == 48 and s["groups"] == 48, "Failed learned copy")
    parent = next(r for r in calibration() if
                  (r["records"], r["cell"], r["diversity"]) == (24, "packet_on", "repeat"))
    rng = Random(7310)
    order = digest([i for _ in range(128) for i in rng.sample(range(768), 768)])
    for d in runs:
        require(all(d[k] == parent[k] for k in ("parameters", "seed", "records", "initial", "restart",
                                                "validation", "practice"))
                and d["train_tokens"] == 9830400 and d["order"] == order, "Different design")
        require(tuple(x["step"] for x in d["rows"]) == STEPS, "Unexpected schedule")
        old = None
        for i, row in enumerate(d["rows"]):
            check_row(row, old, d["branch"])
            if row["step"] <= 768:
                p = parent["rows"][i]
                require(p["model"] == row["model"] and p["practice"] == row["practice"]
                        and comparable(row) == comparable(runs[0]["rows"][i]), "Different starting point")
            old = row
        require(d["milestones"] == milestones(d["rows"]), "Changed milestone")
    require(runs[0]["interruption"]["verified_steps"] == list(STEPS[:-1]), "Missing replay")
    return runs


def audit(path=ROOT/"runs.jsonl"):
    return verify(list(map(json.loads, path.read_bytes().splitlines())))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sources", type=Path, nargs=4, metavar="RUN")
    parser.add_argument("--interrupted", type=Path)
    args = parser.parse_args()
    if bool(args.sources) != bool(args.interrupted):
        parser.error("Provide both the four completed runs and the interrupted attempt")
    if args.sources:
        for run in reduce_all(args.sources, args.interrupted):
            print(json.dumps(run, separators=(",", ":"), allow_nan=False))
    else:
        for run in audit():
            end = run["rows"][-1]
            print(run["branch"], end["fit"], end["exact"], end["groups"], run["milestones"])
