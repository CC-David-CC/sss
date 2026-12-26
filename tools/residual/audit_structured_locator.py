"""Check the structured locator diagnostic and bind its replay to the original smoke."""

import argparse
import json
from pathlib import Path

from sss.suites.ascii_school.structured_teaching import NUISANCE, RELEVANT
from .structured_smoke import ROOT as SMOKE, verify as verify_smoke

ROOT = SMOKE.parent / "locator"
N = 48
MODES = {"trace", "attention", "permuted", "shifted", "oracle", "wrong"}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def behavior(data):
    exact, groups = data["exact"], data["groups"]
    require(0 <= groups <= exact <= data["stop"] <= data["count"] == N
            and set(data["edits"]) == set(NUISANCE+RELEVANT), "Invalid behavior")
    common = data["common"]
    require(common["complete"] == groups and common["families"] == N and common["total"] == N*8
            and common["exact"] == exact+sum(e["correct"] for e in data["edits"].values()),
            "Whole-answer mismatch")
    for kind, names in (("relevant", RELEVANT), ("nuisance", NUISANCE)):
        edits = [data["edits"][k] for k in names]
        for k in ("both", "flips"):
            require(common[kind][k] == sum(e[k] for e in edits), "Inconsistent paired score")
        for e in edits:
            bound = e["flips"] if kind == "relevant" else N-e["flips"]
            require(0 <= e["flips"] <= N and groups <= e["both"] <= min(bound, exact, e["correct"])
                    and e["correct"] <= N, "Impossible edit")


def effect(record, delta):
    require(record["delta"] == delta and -N <= record["low"] <= record["high"] <= N,
            "Wrong paired difference")


def verify_stage(stage):
    free, loc = stage["free"], stage["locations"]
    behavior(free)
    require(set(loc) == MODES and 0 <= stage["mass"] <= 1 and len(stage["match"]) == 2
            and all(0 <= n <= N for n in [*stage["match"], stage["agree"]]), "Missing locator")
    for item in loc.values():
        direct = item["direct"]
        behavior(direct)
        require(0 <= item["all_rows"] <= item["rows"] <= direct["exact"]
                and item["all_rows"] <= direct["groups"] and direct["stop"] == N
                and 0 <= item["row_and_answer"] <= item["rows"]
                and 0 <= item["wrong_row_correct"] <= N-item["rows"]
                and item["row_and_answer"]+item["wrong_row_correct"] == free["exact"],
                "Row and answer identities disagree")
    require(loc["wrong"]["rows"] == 0 and loc["oracle"]["all_rows"] == N,
            "Failed locator controls")
    for key in ("attention", "permuted"):
        effect(stage["row_effect"][key], loc["trace"]["rows"]-loc[key]["rows"])


def verify(rows):
    smoke = {r["cell"]: r for r in verify_smoke(json.loads(SMOKE.read_bytes()))}
    calibration = SMOKE.parent / "calibration" / "runs.jsonl"
    prior = {(r["cell"], r["diversity"]): r for r in map(json.loads, calibration.read_text().splitlines())
             if r["records"] == 24}
    order = [(c, d) for c in smoke if not c.endswith("_copy") for d in ("repeat", "new")]
    require([(r["cell"], r["diversity"]) for r in rows] == order, "Incomplete replay")
    for mode in ("repeat", "new"):
        require(len({(r["order"], r["practice"]) for r in rows if r["diversity"] == mode}) == 1,
                "Unequal practice")
    for r in rows:
        source = smoke[r["cell"]]
        original = prior[r["cell"], r["diversity"]]
        require(all(r[k] == original[k] for k in ("order", "practice", "validation", "seed"))
                and [(x["model"], x["step"]) for x in r["rows"]] ==
                [(x["model"], x["step"]) for x in original["rows"]], "Calibration mismatch")
        require(r["seed"] == source["seed"] and r["validation"] == source["panels"]["validation"]
                and [t["step"] for t in r["rows"]] == [0, 96, 384, 768]
                and r["rows"][0]["model"] == source["initial"] and r["rows"][1]["model"] == source["final"]
                and r["seconds"] > 0 and r["peak"] > 0, "Changed replay")
        for i, t in enumerate(r["rows"]):
            require(len(t["stages"]) == 4, "Missing stage")
            for stage in t["stages"]:
                verify_stage(stage)
            if i < 2:
                for observed, old in zip(t["stages"], source["rounds"][2*i]["stages"], strict=True):
                    require(observed["locations"]["attention"]["rows"] == old["top_row"]
                            and all(observed["free"][k] == old[k] for k in ("exact", "groups", "stop")),
                            "Smoke behavior changed")
        final = r["rows"][-1]
        free = final["stages"][-1]["free"]
        patches = final["patches"]
        require(set(patches) == MODES, "Missing patch")
        base = patches["trace"]["scores"]["groups"]
        effect(final["group_effect"]["free"], base-free["groups"])
        for name, p in patches.items():
            behavior(p["scores"])
            for field, prefix in (("exact", ""), ("groups", "groups_")):
                lost, rescued = p[prefix+"lost"], p[prefix+"rescued"]
                require(0 <= lost <= free[field] and 0 <= rescued <= N-free[field]
                        and p["scores"][field] == free[field]-lost+rescued, "Unpaired rescue")
            if name != "trace":
                effect(final["group_effect"][name], base-p["scores"]["groups"])
    return rows


def aggregate(root, originals):
    result = []
    for cell in ("sequence_off", "packet_off", "sequence_on", "packet_on"):
        for mode in ("repeat", "new"):
            name = cell+"-"+mode+".json"
            row = json.loads((root / name).read_bytes())
            prior = json.loads((originals / name).read_bytes())
            require(all(row[k] == prior[k] for k in ("order", "validation", "practice", "seed", "cell", "diversity")),
                    "Different experiment")
            for t, ref in zip(row["rows"], prior["rows"], strict=True):
                require((t["step"], t["model"]) == (ref["step"], ref["model"]), "Checkpoint drift")
                for s, old in zip(t["stages"], ref["stages"], strict=True):
                    require(s["locations"]["attention"]["rows"] == old["top_row"]
                            and all(s["free"][k] == old[k] for k in ("exact", "groups", "stop", "unique")),
                            "Changed native execution")
            result.append(row)
    return verify(result)


def audit(path=ROOT / "replay.jsonl"):
    return verify(list(map(json.loads, path.read_text().splitlines())))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--source", type=Path, nargs=2, metavar=("REPLAY", "ORIGINAL"))
    p.add_argument("--out", type=Path, default=ROOT / "replay.jsonl")
    args = p.parse_args()
    if args.source:
        result = aggregate(*args.source)
        with args.out.open("x") as f:
            for r in result:
                f.write(json.dumps(r, separators=(",", ":"), allow_nan=False)+"\n")
    for row in audit(args.out):
        z = row["rows"][-1]
        a = z["stages"][-1]
        print(row["cell"], row["diversity"], a["locations"]["trace"]["rows"],
              a["locations"]["attention"]["rows"], a["free"]["exact"], z["patches"]["trace"]["scores"]["exact"])
