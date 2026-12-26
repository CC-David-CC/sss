"""Private switch trajectory to aggregate diagnostics, including the never-taught control."""

import argparse
import json
from math import isfinite
from pathlib import Path
from random import Random

from sss.records import digest, file_sha256
from .audit_structured_calibration import audit as calibration, check_stage
from .audit_structured_delayed import (
    BRANCHES, STEPS, audit as pilot, compact, first, milestones, read, require,
)
from .audit_structured_replication import behavior
from .structured_smoke import turnover

SWITCH = (*STEPS[:4], 769, 772, 784, 832, 896, 960, 1152)
ARMS = (*BRANCHES, "packet_off")
PATHS = ("current", "old_readout", "old_features")


def crossings(rows):
    result = {}
    for name in PATHS:
        def dropped(r):
            return r["cross"][name]["relative"]["location"]["lost"] >= 3
        result[name] = dict(first=first(rows, dropped), sustained=first(rows, dropped, 2))
    return result


def reduce_run(path, baseline=False):
    info, raw = read(path)
    rows = []
    for i, r in enumerate(raw):
        row = compact(r, raw[i-1] if i else None)
        if not baseline and r["step"] >= 768:
            row.update(cross={}, fixed_loss=r["fixed_loss"], interval=r["interval"],
                       movement=r["cross"]["movement"])
            for name in PATHS:
                value = r["cross"][name]
                view = {k: value[k] for k in ("rows", "free", "strict_rows", "loss")}
                view["relative"] = {}
                for k, mask in value["masks"].items():
                    n = {"original": view["free"]["exact"], "strict": view["free"]["groups"],
                         "location": view["strict_rows"][-1]}.get(k)
                    if n is None:
                        n = view["free"]["edits"][k]["both"]
                    require(sum(mask) == n, "Wrong switch mask")
                    view["relative"][k] = turnover(raw[3]["cross"]["current"]["masks"][k], mask)
                row["cross"][name] = view
            row["direct"] = r["cross"]["current"]["direct"]
        rows.append(row)
    result = {k: info[k] for k in ("branch", "seed", "initial", "restart", "practice",
                                   "parameters", "torch", "order", "validation")}
    result.update(rows=rows, milestones=milestones(rows) if baseline else crossings(rows[3:]))
    return result


def check_loss(loss):
    require(len(loss) == 4, "Missing stage")
    for a, b, c, total in loss:
        require(all(isfinite(v) and v >= 0 for v in (a, b, c, total))
                and abs((a+b)*.5+c-total) < 1e-4, "Inconsistent helper loss")


def check_probe(row, ref):
    current = row["cross"]["current"]
    require(current["rows"][-1] == row["trace"] and current["strict_rows"][-1] == row["trace_groups"]
            and all(v == row["edits"][k][m] for k, e in current["free"]["edits"].items() for m, v in e.items())
            and all(current["free"][k] == row[k] for k in ("exact", "groups", "stop", "unique")),
            "Changed ordinary answers")
    motion = row["movement"]
    changes = [motion[k] for k in ("token", "helper", "prompt")]+motion["payload"]
    require(len(changes) == 7 and all(isfinite(x) and x >= 0 for x in changes)
            and (row["step"] != 768 or max(changes) == 0), "Invalid movement")
    check_loss(row["fixed_loss"])
    for method in PATHS:
        probe = row["cross"][method]
        check_loss(probe["loss"])
        behavior(probe["free"], 48, False)
        require(len(probe["rows"]) == len(probe["strict_rows"]) == 4
                and all(0 <= a <= b <= 48 for a, b in zip(probe["strict_rows"], probe["rows"])),
                "Invalid location")
        def scores(view):
            return dict(original=view["free"]["exact"], strict=view["free"]["groups"],
                        location=view["strict_rows"][-1],
                        **{k: v["both"] for k, v in view["free"]["edits"].items()})
        base = scores(ref)
        require(set(probe["relative"]) == set(base), "Missing contrasts")
        for k, n in scores(probe).items():
            t = probe["relative"][k]
            require(min(t.values()) >= 0 and t["retained"]+t["lost"] == base[k]
                    and t["retained"]+t["gained"] == n and sum(t.values()) <= 48,
                    "Bad switch turnover")
        if row["step"] == 768:
            require(probe == ref, "Unequal starting readouts")
    require(set(row["direct"]) == {"oracle", "wrong", "trace", "shifted", "permuted"}
            and row["direct"]["oracle"]["groups"] == 48, "Missing direct control")
    for direct in row["direct"].values():
        behavior(direct, 48, False)


def audit(data):
    pilots = {p["branch"]: p for p in pilot()}
    off = next(r for r in calibration() if
               (r["records"], r["diversity"], r["cell"]) == (24, "repeat", "packet_off"))
    require(len(data) == 6, "Missing run")
    for j, (arm, run) in enumerate(zip((*ARMS, "packet_off"), data, strict=True)):
        baseline = j == 5
        steps = STEPS if baseline else SWITCH
        source = pilots.get(arm, off)
        rows = run["rows"]
        rng = Random(7310)
        order = digest([i for _ in range(steps[-1]//96) for i in rng.sample(range(768), 768)])
        require(run["branch"] == arm and tuple(r["step"] for r in rows) == steps
                and run["order"] == order and all(run[k] == source[k] for k in (
                    "initial", "seed", "parameters", "validation", "practice", "restart")), "Different design")
        for i, row in enumerate(rows):
            step = row["step"]
            check_stage(row)
            require(row["taught"] == (arm != "packet_off" and (step <= 768 or arm in ("continue", "restart_taught")))
                    and row["controls"]["oracle"]["groups"] == row["wrong_flips"] == 48
                    and not any(row["controls"][k]["groups"] for k in ("constant", "blind", "dynamic_wrong"))
                    and 0 <= row["fit"] <= 768 and row["elapsed"] >= row["train_s"] >= 0
                    and row["peak"] > 0, "Wrong teaching, control or cost")
            if step <= 768:
                require(row["model"] == source["rows"][i]["model"], "Changed prefix")
            if step in (768, 1152):
                prior = (pilots[arm] if arm in pilots else data[-1])["rows"][STEPS.index(step)]
                require(all(row[k] == prior[k] for k in ("model", "fit", "trace", "trace_groups", "patches",
                                                        "exact", "groups", "practice")), "Changed anchor")
            if step >= 768 and not baseline:
                check_probe(row, rows[3]["cross"]["current"])
        require(run["milestones"] == (milestones(rows) if baseline else crossings(rows[3:])), "Bad crossing")
    return data


def main():
    p = argparse.ArgumentParser()
    p.add_argument("file", type=Path)
    p.add_argument("--sources", type=Path, nargs=2, metavar=("SWITCH", "BASELINE"))
    args = p.parse_args()
    if args.sources:
        root, baseline = args.sources
        rows = [reduce_run(root/(a+".jsonl")) for a in ARMS]+[reduce_run(baseline, True)]
        audit(rows)
        with args.file.open("x") as out:
            for item in rows:
                print(json.dumps(item, separators=(",", ":"), allow_nan=False), file=out)
    data = audit(list(map(json.loads, args.file.read_bytes().splitlines())))
    print(file_sha256(args.file))
    for r in data:
        print(r["branch"], r["milestones"])


if __name__ == "__main__":
    main()
