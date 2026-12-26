"""Verify binding allocations and release paired aggregate observations."""

import argparse
import json
from pathlib import Path
from statistics import mean

from sss.records import digest
from .dnpa_binding import ARMS, BUDGETS, SEEDS, STEPS, binding_data, schedule
from .dnpa_comparison import paired


def check_allocation(entry, event, arm):
    fields = [(j//6 % 2) ^ q for j, q in zip(entry["order"], entry["query"], strict=True)][:16]
    use = [fields[j] for j in entry["permutation"]] if arm == "shuffle" else fields
    if (event["fields"] != fields or event["use"] != use or sorted(use) != sorted(fields)
            or sum(entry["query"][:16]) != 8 or ((event["lead"] is None) != (arm in ("exact", "query")))):
        raise ValueError("Unmatched requests, write counts or chronology")


def collect(root, ids, calibration, seed, budget, arm, *, validate=check_allocation):
    path = root / f"{seed}-{budget}-{arm}"
    def load(name):
        return json.loads((path / (name+".json")).read_text())
    curve, trace, replay = map(load, ("curve", "events", "replay"))
    spec = curve["spec"]
    plan = schedule(seed, budget)
    if (spec["panels"] | {"heldout": replay["heldout"]} != ids
            or spec["order"] != digest(plan) or spec["pilot"] != digest(calibration)
            or (spec["seed"], spec["budget"], spec["arm"]) != (seed, budget, arm)):
        raise ValueError("Unmatched contract")
    for step, (entry, event) in enumerate(zip(plan, trace, strict=True), 1):
        if event["step"] != step:
            raise ValueError("Stale event")
        validate(entry, event, arm)
    rows, outcomes = [], {}
    last = 0
    keys = ("correct", "ready", "groups", "ready_nll", "nll", "nll_fields", "gate", "brier", "edits", "probe_s")
    for step, t, h in zip(STEPS, curve["rows"], replay["observations"], strict=True):
        if t["step"] != step or len(h["edits"]) != 10:
            raise ValueError("Missing checkpoint or intervention")
        for k, field in (("mask", "groups"), ("answer_mask", "correct")):
            if (len(h[k]) != 192 or any(type(x) is not int or x not in (0, 1) for x in h[k])
                    or sum(h[k]) != h[field]):
                raise ValueError("Mask mismatch")
        if any(x > y for x, y in zip(h["mask"], h["answer_mask"], strict=True)):
            raise ValueError("Impossible group")
        events = trace[last:step]
        fit = [mean(e["nll"][j] for e in events) for j in range(2)] if events else None
        row = dict(seed=seed, budget=budget, arm=arm, training=t, practice_nll=fit,
                   heldout={k: h[k] for k in keys})
        rows.append(row)
        outcomes[step] = h
        last = step
    probes = sum(h["probe_s"] for h in outcomes.values())
    elapsed = probes + curve["seconds"]
    result = dict(spec=spec, seconds=curve["seconds"], probes=probes,
                  step_s=mean(e["total"] for e in trace),
                  lead_s=mean(e["lead"] for e in trace if e["lead"] is not None)
                  if any(e["lead"] is not None for e in trace) else None,
                  field_two=[sum(sum(e["fields"]) for e in events) for events in (trace[:24], trace[24:])])
    for k, label in (("answer_mask", "answers"), ("mask", "groups")):
        a, b, c = [outcomes[i][k] for i in (0, calibration["middle"], 48)]
        kept = [int(not x and y and z) for x, y, z in zip(a, b, c, strict=True)]
        result[label] = sum(kept)
        result[label+"_per_s"] = sum(kept)/elapsed
        result[label+"_lost"] = sum(y and not z for y, z in zip(b, c, strict=True))
    return result, rows, kept


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    _, ids = binding_data(("practice", "validation", "heldout"))
    calibration = json.loads((args.root / "pilot.json").read_text())
    runs = {(s, b, a): collect(args.root, ids, calibration, s, b, a)
            for s in SEEDS for b in BUDGETS for a in ARMS}
    results, effects = {}, {}
    for s in SEEDS:
        if len({(runs[s, b, a][0]["spec"]["parent"], runs[s, b, a][1][0]["training"]["model"])
                for b in BUDGETS for a in ARMS}) != 1:
            raise ValueError("Unpaired models")
    for b in BUDGETS:
        results[b] = {a: [runs[s, b, a][0] for s in SEEDS] for a in ARMS}
        effects[b] = {}
        for a, other, c in (("semantic", b, "exact"), ("semantic", b, "shuffle"),
                            ("exact", b, "query"), ("exact", b, "uniform"),
                            ("exact", "skew", "exact"), ("semantic", "skew", "semantic")):
            if a == c and other == b:
                continue
            effects[b][a+"-"+other+"-"+c] = paired(
                [[x-y for x, y in zip(runs[s, b, a][2], runs[s, other, c][2], strict=True)] for s in SEEDS])
    args.out.mkdir()
    with (args.out / "summary.json").open("x") as out:
        json.dump(dict(calibration=calibration, panels=ids, results=results, effects=effects),
                  out, indent=2, allow_nan=False)
        out.write("\n")
    with (args.out / "curves.jsonl").open("x") as out:
        for _, rows, _ in runs.values():
            for row in rows:
                out.write(json.dumps(row, separators=(",", ":"), allow_nan=False)+"\n")


if __name__ == "__main__":
    main()
