"""Paired offline E2 slot screen. Read finalized exports only. No training or online claims."""

import argparse
from collections import Counter
import json
from math import isfinite
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.learned.comparisons import retained, select
from sss.suites.ascii_school.learned.statistics import report_change
from sss.suites.ascii_school.learned.curriculum import READINGS, SEEDS, program
from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.grading import grade, groups
from sss.suites.ascii_school.learned.ledger import put, sha, stable
from sss.suites.ascii_school.learned.slot_learning import PROTOCOL, identify, validate_interval
from .instructions import ROOT, validated_bank
from .policies import verified_steps


PANELS = ("validation", "fresh")
FAMILIES = ("BA", "familiar", "familiar_only", "familiar_crossing", "AA", "AB", "BB")
ARMS = ("control", "treatment")


def pointer(row, reached, correct):
    """Prefer the requested slot strictly. A tie is neither a preference nor a missed call."""
    p, ties, both = (row[k] for k in ("preferred", "tied", "both"))
    mass, ce = row["target_mass"], row["ce_sum"]
    need(all(type(x) is int and x >= 0 for x in (reached, p, ties, correct, both))
         and reached == row["reached"] and correct == row["correct_action"] <= reached
         and p + ties <= reached and max(0, p+correct-reached) <= both <= min(p, correct)
         and 0 <= mass <= reached and 0 <= ce and isfinite(ce)
         and (reached or not ce), "Inconsistent selection evidence")
    return dict(reached=reached, preferred=p, ties=ties, correct_operation=correct, both=both,
                mean_target_mass=mass/reached if reached else None,
                mean_nats=ce/reached if reached else None)


def replay(folder, step, panel, checked, slots):
    """Regenerate all six edits and check action counts against traces, including crossing edits."""
    meta = json.loads((folder/f"step-{step}.json").read_bytes())
    path = folder/meta["folder"]
    need(path.parent == folder and not path.is_symlink(), "Bad attempt folder")
    raw = json.loads(stable(path/"observations.json", meta["observations"]))["panels"][panel]
    episodes = validated_bank(panel, True)
    descriptors = list(groups(episodes))
    events = raw["events"]
    need(checked["decisions"] == digest(events) and [k for k, _ in descriptors] == list(checked.members)
         and all(1 <= len(view) <= 2 and all(len(call) == 10 and call[0] == 1 for call in view)
                 for view in events), "Changed controller calls")
    scores, marks, _ = grade(episodes, descriptors, events, "binary")
    need(marks == checked.members and scores == checked["scores"], "Failed independent regrade")
    if slots is None:
        return {}
    reached, correct = Counter(), Counter()
    for i, (_, views) in enumerate(descriptors):
        for j, (_, _, ops, _) in enumerate(views):
            for hop, call in enumerate(events[i*6+j]):
                group = f"{program(ops)}/{hop+1}"
                reached[group] += 1
                correct[group] += int(call[1] == 0 and call[2] == ops[hop])
    names = {f"{pair}/{hop}" for pair in ("AA", "AB", "BA", "BB") for hop in (1, 2)}
    need(set(reached) <= set(slots) <= names, "Extra or missing operation cells")
    return {k: pointer(slots.get(k, Counter()), reached[k], correct[k]) for k in sorted(names)}


def check_pair(control, treatment, registry, pins):
    before, after = control[0], treatment[0]
    seed = before["seed"]
    need(seed in SEEDS and after == identify(before), "Unmatched histories")
    spec = registry["seeds"][str(seed)]
    need(pins["protocol"] == PROTOCOL and pins["seeds"][str(seed)] ==
         dict(control=digest(before), treatment=digest(after))
         and before["order"] == spec["requests_by_arm"]["binary"]
         and spec["examples_per_arm"] == 8*READINGS[-1], "Protocol or stream mismatch")
    for arm, (_, rows, saves) in zip(ARMS, (control, treatment), strict=True):
        code = pins["code"][arm]
        need(sha(code) and set(rows) == set(saves) == set(READINGS)
             and saves[0]["model"] == spec["initial_model"]
             and all(s["code"] == code for s in saves.values()), "Missing, mixed or mismatched save")
        for step in READINGS:
            ivs = rows[step]["intervals"]
            supervised = arm == "treatment"
            need((len(ivs) == (12 if step else 0)) and ("attention" in rows[step]) == supervised
                 and (not supervised or set(rows[step]["attention"]) == set(rows[step]["panels"])),
                 "Missing treatment evidence")
            for i, iv in enumerate(ivs):
                need(iv["steps"] == 256 and ("selector" in iv) == supervised, "Wrong interval")
                if supervised:
                    validate_interval(iv, step-3072+256*i)
    need(pins["code"]["control"] == registry["source_digest"], "Mismatched historical source")
    for step in READINGS:
        for panel in (*PANELS, "practice"):
            a, b = (run[1][step]["panels"][panel] for run in (control, treatment))
            need(a["ids"] == b["ids"] and (step or a["decisions"] == b["decisions"]),
                 "Panel or initialization changed")
    return seed


def paired(control, treatment, metric="strict"):
    """Compare common table IDs at both readings. A total alone cannot recover retention."""
    panels = {}
    for name in FAMILIES:
        cells, common = {}, []
        for arm, rows in zip(ARMS, (control, treatment), strict=True):
            first, last = [select(row.members, name, arm="binary") for row in rows]
            keep = retained(first, last, metric)
            common.append(keep)
            before, after = [{k: v[metric] for k, v in items.items()} for items in (first, last)]
            shift = report_change(before, after)
            need(shift["retained"] == sum(keep.values()), "Retention mismatch")
            cells[arm] = dict(before=sum(before.values()), after=sum(after.values()), **shift)
        contrast = report_change(*common, detailed=True)
        need(contrast["delta"]["numerator"] == cells["treatment"]["retained"]-cells["control"]["retained"],
             "Paired denominator drift")
        panels[name] = dict(n=len(common[0]), contrast=contrast, **cells)
    return panels


def cost(rows):
    ivs = [i for s in READINGS for i in rows[s]["intervals"]]
    eval_costs = [p["cost"] for s in READINGS for p in rows[s]["panels"].values()]
    return dict(train_seconds=sum(v["seconds"] for v in ivs),
                eval_seconds=sum(c["elapsed_s"] for c in eval_costs),
                train_lookups=sum(v["lookups"] for v in ivs),
                eval_lookups=sum(c["calls"] for c in eval_costs),
                child_seconds=sum(x["elapsed_s"] for x in rows.values()),
                training_requests=sum(v["requests"] for v in ivs))


def contrast(folders, pins):
    runs = tuple(verified_steps(folder) for folder in folders)
    registry = json.loads((ROOT/"controller.json").read_bytes())
    seed = check_pair(*runs, registry, pins)
    readers = json.loads((ROOT/"parents.json").read_bytes())
    reader, = [r for r in readers if r["seed"] == seed and r["schedule"] == "p4_fields" and r["step"] == 49152]
    need(reader["checkpoint"] == runs[0][0]["parent"] and reader["parameters"] == 30451712,
         "Wrong reader, architecture or pre-switch history")
    panels, costs, receipts, clocks = {}, {}, {}, {}
    for arm, (record, rows, models) in zip(ARMS, runs, strict=True):
        receipts[arm] = dict(run=digest(record), order=record["order"], bank=record["bank"], saves=models)
        costs[arm] = cost(rows)
        clocks[arm] = [dict(step=s-3072+256*(i+1), loss=iv["loss"], norm=iv["norm"],
                            requests=iv["requests"], lookups=iv["lookups"], selector=iv.get("selector"))
                       for s in READINGS for i, iv in enumerate(rows[s]["intervals"])]
    for name in PANELS:
        history = {}
        for arm, folder, (_, rows, _) in zip(ARMS, folders, runs, strict=True):
            points = []
            for step in READINGS:
                r = rows[step]
                panel = r["panels"][name]
                pointers = replay(folder, step, name, panel, r.get("attention", {}).get(name))
                scores = {key: panel["scores"][key] for key in (*FAMILIES, "all")}
                need(scores["BA"]["groups"] == 576 and scores["familiar"]["groups"] == 1728,
                     "Development panel drift")
                points.append(dict(step=step, counts=scores, pointer=pointers, events_sha256=panel["decisions"]))
            history[arm] = points
        last = [[rows[s]["panels"][name] for s in READINGS[-2:]] for _, rows, _ in runs]
        metrics = {m: paired(*last, metric=m) for m in ("strict", "original", "endpoint", "final_strict")}
        for key in ("BA", "familiar"):
            cell = metrics["strict"][key]
            for arm in ARMS:
                kept = cell[arm]["retained"]
                cell[arm]["seconds_per_retained"] = costs[arm]["train_seconds"]/kept if kept else None
                cell[arm]["screen_90"] = 10*kept >= 9*cell["n"]
        panels[name] = dict(series=history, metrics=metrics)
    return dict(version=1, name=PROTOCOL["version"], protocol=digest(PROTOCOL), pins=digest(pins),
                seed=seed, parent=reader["checkpoint"], fingerprint=reader["model"],
                readers_frozen=True, controller_parameters=24648, method="offline_join",
                operational_pass=None, receipts=receipts, costs=costs, clocks=clocks, panels=panels)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("control", "treatment", "out"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    pins = json.loads((ROOT/"slot-pairs.json").read_bytes())
    report = contrast((args.control, args.treatment), pins)
    print("Paired screen", report["seed"], put(args.out, report))


if __name__ == "__main__":
    main()
