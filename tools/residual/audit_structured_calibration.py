"""Reconcile the two longer development calibrations with the 96-update runs."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path
from random import Random

from sss.records import digest
from sss.suites.ascii_school.structured_selection import restrict
from sss.suites.ascii_school.structured_teaching import NUISANCE, RELEVANT, panels
from .structured_smoke import CELLS, ROOT, turnover, verify as smoke_check

PUBLIC = ROOT.parent / "calibration" / "runs.jsonl"
RUNS = [(n, cell, mode) for n in (24, 4) for cell in CELLS[2:]
        for mode in (("repeat", "new") if n == 24 else ("new",))]
STEPS = [0, 96, 384, 768]


def reduce_run(raw, n):
    # Retain only model and panel identities, budgets and aggregate measurements.
    result = {k: raw[k] for k in ("cell", "diversity", "seed", "initial", "validation", "order",
                                  "practice", "parameters", "train_tokens", "elapsed", "peak", "restart")}
    result.update(records=raw.get("records", n), rows=[])
    old = None
    for r in raw["rows"]:
        item = {k: r[k] for k in ("step", "model", "practice", "train_s", "probe_s", "patches")}
        item["first"] = sum(r["first"])
        item["recent"] = sum(r["recent"]) if r["recent"] is not None else None
        for field in ("first", "recent", "correct", "groups"):
            if field != "recent" or r["step"]:
                turnover(r[field], r[field])
        for field, score in (("correct", "exact"), ("groups", "groups")):
            if sum(r[field]) != r["stages"][-1][score]:
                raise ValueError("Invalid private pass mask")
            if old:
                item[score+"_change"] = turnover(old[field], r[field])
        item["controls"] = {k: [v["exact"], v["groups"], v["unique"]]
                            for k, v in {**r["controls"], **r["negative"]}.items()}
        item["wrong_flips"] = r["controls"]["dynamic_wrong"]["edits"]["needed"]["flips"]
        item["stages"] = [{k: s[k] for k in ("exact", "groups", "unique", "stop", "loss", "top_row",
                                              "support_mass", "edits")} for s in r["stages"]]
        result["rows"].append(item)
        old = r
    return result


def design(n, mode, groups):
    rng = Random(7310)
    indices = [i+(768*b if mode == "new" else 0) for b in range(8)
               for i in rng.sample(range(768), 768)]
    val = digest([{k: asdict(v) for k, v in group.items()} for group in groups["validation"]])
    train = digest([asdict(groups["practice"][i]["original"]) for i in indices])
    return n, mode, val, train, digest(indices)


def check_stage(s):
    if (set(s["edits"]) != set(RELEVANT+NUISANCE)
            or not 0 <= s["groups"] <= s["exact"] <= s["stop"] <= 48
            or not 1 <= s["unique"] <= 48 or not 0 <= s["top_row"] <= 48
            or not 0 <= s["support_mass"] <= 1):
        raise ValueError("Invalid observation")
    for name, row in s["edits"].items():
        bound = row["flips"] if name in RELEVANT else 48-row["flips"]
        if (not 0 <= bound <= 48 or not 0 <= row["correct"] <= 48
                or not s["groups"] <= row["both"] <= min(bound, row["correct"], s["exact"])):
            raise ValueError("Impossible pair")


def verify(data, *, rebuild=False):
    if [(d["records"], d["cell"], d["diversity"]) for d in data] != RUNS:
        raise ValueError("Missing or reordered run")
    controls = {r["cell"]: r for r in smoke_check(json.loads(ROOT.read_bytes()))}
    for cell in CELLS[:2]:
        a = controls[cell]["rounds"][-1]["stages"][-1]
        if a["exact"] < 44 or a["edits"]["needed"]["both"] < 39:
            raise ValueError("Missing learned positive control")
    designs = {(d["records"], d["diversity"], d["validation"], d["practice"], d["order"]) for d in data}
    if len(designs) != 3 or len({x[2] for x in designs}) != 2:
        raise ValueError("Unmatched panels")
    if rebuild:
        full = panels(extra=7*768)
        if designs != {design(24, "repeat", full), design(24, "new", full),
                       design(4, "new", restrict(full))}:
            raise ValueError("Panel or order mismatch")
    for d in data:
        original = controls[d["cell"]]
        if (d["initial"] != original["initial"] or d["seed"] != 7310 or d["parameters"] != 30451712
                or d["train_tokens"] != 6144*(4+d["records"]*4)
                or [r["step"] for r in d["rows"]] != STEPS):
            raise ValueError("Changed training conditions")
        if d["records"] == 24 and (d["validation"] != original["panels"]["validation"]
                                   or d["restart"] != original["restart"]
                                   or d["rows"][1]["model"] != original["final"]):
            raise ValueError("Different 96-update checkpoint")
        old = None
        for r in d["rows"]:
            c = r["controls"]
            recent = r["recent"]
            if ((not r["step"] and recent is not None)
                    or (r["step"] and (type(recent) is not int or not 0 <= recent <= 48))):
                raise ValueError("Invalid recent practice measurement")
            if (c["oracle"][:2] != [48, 48] or c["blind"][2] != 1 or r["wrong_flips"] != 48
                    or any(c[k][1] for k in ("dynamic_wrong", "constant", "blind"))
                    or len(r["stages"]) != 4 or not 0 <= r["first"] <= 48
                    or set(c) != {"constant", "oracle", "dynamic_wrong", "permutation", "blind", "permuted"}
                    or any(not 0 <= groups <= exact <= 48 or not 1 <= unique <= 48
                           for exact, groups, unique in c.values())):
                raise ValueError("Invalid control or practice scores")
            for s in r["stages"]:
                check_stage(s)
            last = r["stages"][-1]
            for patch in r["patches"].values():
                if patch["exact"] != last["exact"] + patch["rescued"] - patch["lost"]:
                    raise ValueError("Invalid intervention")
            if old:
                for score in ("exact", "groups"):
                    delta = r[score+"_change"]
                    if (delta["retained"]+delta["gained"] != last[score]
                            or delta["retained"]+delta["lost"] != old[score] or min(delta.values()) < 0):
                        raise ValueError("Invalid turnover")
            old = last
    return data


def audit(path=PUBLIC, *, rebuild=False):
    return verify([json.loads(line) for line in path.read_bytes().splitlines()], rebuild=rebuild)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", nargs=2, type=Path, metavar=("FULL", "FOUR"))
    parser.add_argument("--rebuild", action="store_true")
    args = parser.parse_args()
    if args.sources:
        roots = dict(zip((24, 4), args.sources))
        runs = [reduce_run(json.loads((roots[n]/(cell+"-"+mode+".json")).read_bytes()), n)
                for n, cell, mode in RUNS]
        for run in verify(runs, rebuild=True):
            print(json.dumps(run, separators=(",", ":"), allow_nan=False))
    else:
        for run in audit(rebuild=args.rebuild):
            final = run["rows"][-1]["stages"][-1]
            print(run["records"], run["cell"], run["diversity"], final["exact"], final["groups"])
