"""Validated paired tables for frozen controller candidates. Read verified children only."""

import argparse
from itertools import product
import json
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.learned.comparisons import ScoreRow, compare, four_arms
from sss.suites.ascii_school.learned.curriculum import MODES, READINGS, SEEDS
from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.ledger import put, stable

from .instructions import instruction_flags, outcomes, validated_bank


def verified_steps(folder, *, by_instruction=False):
    record, rows, models = None, {}, {}
    for step in READINGS:
        meta = json.loads((folder/f"step-{step}.json").read_bytes())
        if record is None:
            record = meta["identity"]
        need(record == meta["identity"] and digest(record) == meta["run_id"] == folder.name
             and meta["status"] == "COMPLETE" and meta["cursor"] == step*8 and meta["step"] == step,
             "Partial or wrong controller")
        attempt = folder/meta["folder"]
        need(attempt.parent == folder and not attempt.is_symlink() and
             file_sha256(attempt/"controller.pt") == meta["sha256"], "Missing verified save")
        if step:
            need(meta["prior"] == dict(step=step-3072, sha256=models[step-3072]["pin"]), "Skipped parent")
        row = json.loads(stable(attempt/"observations.json", meta["observations"]))
        need(row["step"] == step and row["model"] == meta["model"] and row["arm"] == record["arm"]
             and row["controller_parameters"] == 24648
             and set(row["panels"]) == {"practice", "validation", "fresh"}, "Mismatched training record")
        intervals = row["intervals"]
        need(sum(x["steps"] for x in intervals) == (3072 if step else 0)
             and all(x["requests"] == 8*x["steps"] and x["lookups"] <= x["requests"]*4
                     and x["loss"] >= 0 and x["seconds"] > 0 for x in intervals), "Wrong training clock")
        if intervals:
            need(intervals[-1]["model"] == row["model"], "Wrong final state")
        for result in row["panels"].values():
            need(result["cost"]["method"] == "offline_join" and not result["assisted"]
                 and not result["shifted"], "Invalid offline result")
        for name, raw in row["panels"].items():
            joined = ScoreRow(raw)
            if by_instruction and step in READINGS[-2:]:
                bank = validated_bank(name, record["arm"] == "binary")
                joined.same = instruction_flags(bank, joined.members, raw["events"], raw["scores"])
            row["panels"][name] = joined
        rows[step] = row
        models[step] = dict(model=meta["model"], pin=meta["sha256"], code=meta["code"])
    return record, rows, models


def coverage(record, rows, models):
    arm, seed = record["arm"], record["seed"]
    need(arm in MODES and seed in SEEDS, "Unknown treatment")
    train_s = sum(x["seconds"] for r in rows.values() for x in r["intervals"])
    evaluation_s = sum(s["cost"]["elapsed_s"] for r in rows.values() for s in r["panels"].values())
    learned_calls = sum(x["lookups"] for r in rows.values() for x in r["intervals"])
    scored_calls = sum(s["cost"]["calls"] for r in rows.values() for s in r["panels"].values())
    blocks = {}
    for panel in ("practice", "validation", "fresh"):
        series = [rows[j]["panels"][panel] for j in READINGS]
        names = ["all", "familiar", "held", "familiar_only", "familiar_crossing", "held_crossing", "held_only"]
        names.extend(a+b for a, b in product("AB" if arm == "binary" else "ABCD", repeat=2))
        if arm != "binary":
            names.extend(["common", "same_table", "cross_table"])
        matched = compare(*series[-2:], names, arm=arm)
        for n in names:
            if not matched[n]["n"]:
                continue
            kept = matched[n]["strict"]["retained"]
            matched[n]["training_seconds_per_retained"] = train_s/kept if kept else None
        blocks[panel] = dict(retention=matched, counts={str(step): row["scores"] for step, row in
                                                       zip(READINGS, series, strict=True)})
        if hasattr(series[-1], "same"):
            same = outcomes(series[-2].same, series[-1].same, arm)
            for name, item in same.items():
                baseline = matched[name]
                need(item["n"] == baseline["n"] and
                     baseline["strict"]["retained"] <= item["change"]["retained"]
                     <= baseline["original"]["retained"], "Non-nested retained scores")
            blocks[panel]["unchanged_instruction"] = same
    return dict(arm=arm, seed=seed, reader_parameters=record["size"], controller_parameters=24648,
                parent=record["parent"], matched_order=record["order"], bank=record["bank"], models=models,
                cost=dict(train_s=train_s, training_lookups=learned_calls, scored_lookups=scored_calls,
                          evaluation_s=evaluation_s, presentations=98304, updates=12288),
                fingerprints={i: {p: {k: v[k] for k in ("ids", "decisions")} for p, v in r["panels"].items()}
                              for i, r in rows.items()},
                evidence="offline join of real emissions", online_status="requires separate verification",
                panels=blocks)


def render(cohort):
    out = ["# Frozen readers and learned instructions", "",
           "These are complete training intervals with an offline join of the frozen reader’s actual outputs. "
           "Each caller sees only its chosen stopped response. Online timing and transfer require separate verification.",
           "", "| Seed | Program mix | Split | Strict BA at 9,216 | At 12,288 | Retained | Lost | Gained | "
           "Retained familiar | CPU training s |", "|---:|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for seed in SEEDS:
        for arm in MODES:
            result = cohort.get(f"{seed}-{arm}")
            if result is None:
                out.append(f"| {seed} | {arm} | Pending | — | — | — | — | — | — | — |")
                continue
            for name, item in result["panels"].items():
                ref, a = item["retention"]["familiar"], item["retention"]["BA"]
                b = a["strict"]
                out.append(f'| {seed} | {arm} | {name} | {a["before"]["strict"]}/{a["n"]} | '
                           f'{a["after"]["strict"]}/{a["n"]} | {b["retained"]} | {b["lost"]} | {b["gained"]} | '
                           f'{ref["strict"]["retained"]}/{ref["n"]} | {result["cost"]["train_s"]:.2f} |')
    out.extend(["", "Each step needs a matching operation, register source, key and stop. An early or missing "
                "final answer fails. All six views must pass at both readings. Each seed has one training history.",
                "", "[Complete aggregate counts](scores.json) · [Protocol](../PLAN.md)", ""])
    if any("unchanged_instruction" in run["panels"]["fresh"] for run in cohort.values()):
        out.extend(["## Did the same instruction still work on new tables?", "",
                    "We keep the program fixed and vary the starting key and row order. Each group "
                    "must pass its original and both edits at 9,216 and 12,288. The six-view test "
                    "above also changes operations. This diagnostic leaves its threshold unchanged.",
                    "", "| Seed | Arm | Split | Practiced pairs | Held pairs | BA | BA gained | BA lost |",
                    "|---:|---|---|---:|---:|---:|---:|---:|"])
        for run in cohort.values():
            for name in ("validation", "fresh"):
                data = run["panels"][name].get("unchanged_instruction")
                if data is None:
                    continue
                retained = [f'{data[key]["change"]["retained"]}/{data[key]["n"]}'
                            for key in ("familiar", "held", "BA")]
                ba = data["BA"]["change"]
                cells = [run["seed"], run["arm"], name, *retained, ba["gained"], ba["lost"]]
                out.append("| "+" | ".join(map(str, cells))+" |")
        out.append("")
    return "\n".join(out)


def build(paths, *, by_instruction=False):
    summary, pairs = {}, {}
    for directory in paths:
        record, rows, models = verified_steps(directory, by_instruction=by_instruction)
        arm, seed = record["arm"], record["seed"]
        key = f"{seed}-{arm}"
        need(key not in summary, "Duplicate treatment")
        need(record["experiment"] == {"binary": "E2", "balanced": "E3", "concentrated": "E3",
                                      "curriculum": "E5"}[arm] and record["size"] == 30451712,
             "Unmatched control family")
        summary[key] = coverage(record, rows, models)
        if arm in ("balanced", "concentrated"):
            pairs[(seed, arm)] = {panel: [rows[i]["panels"][panel] for i in READINGS[-2:]]
                                  for panel in ("validation", "fresh")}
        del rows
    comparisons = {}
    for seed in SEEDS:
        labels = ("concentrated", "balanced")
        if all((seed, arm) in pairs for arm in labels):
            a, b = [summary[f"{seed}-{k}"] for k in labels]
            need(a["bank"] == b["bank"] and a["parent"] == b["parent"]
                 and a["models"][0]["model"] == b["models"][0]["model"], "Unpaired comparison")
            comparisons[str(seed)] = {panel: four_arms(*(pairs[seed, kind][panel] for kind in labels))
                                      for panel in ("validation", "fresh")}
    return dict(runs=summary, paired=comparisons)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    p.add_argument("ledgers", type=Path, nargs="+")
    p.add_argument("--by-instruction", action="store_true", help="Also regrade unchanged-order views")
    args = p.parse_args()
    data = build(args.ledgers, by_instruction=args.by_instruction)
    args.output.mkdir()
    put(args.output/"scores.json", data)
    with (args.output/"README.md").open("x") as stream:
        stream.write(render(data["runs"]))
