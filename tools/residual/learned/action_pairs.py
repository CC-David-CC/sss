"""Read the actions actually issued by E2, independently of answer correctness."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.learned.comparisons import ScoreRow
from sss.suites.ascii_school.learned.curriculum import READINGS, maps_for, program
from sss.suites.ascii_school.learned.diagnose import NAMES, need
from sss.suites.ascii_school.learned.grading import groups, judge
from sss.suites.ascii_school.learned.ledger import put, stable
from sss.suites.ascii_school.structured_teaching import PAYLOAD, STOP
from .instructions import SAME, validated_bank

PAIRS = ("AA", "AB", "BA", "BB")


def action_pair(events, start):
    """Count both operations only if both were called, even if the second stop failed."""
    need(1 <= len(events) <= 2, "Missing or over-budget trace")
    choices, calls = [], []
    returned = -1
    for i, row in enumerate(events):
        need(len(row) == 10 and all(type(x) is int for x in row), "Malformed call")
        live, table, relation, source, final, key, value, stop, called, valid = row
        need(live == 1 and all(x in (0, 1) for x in (table, relation, source, final, called, valid)),
             "Malformed control field")
        need(key == (returned if source else start), "Key did not match the chosen register")
        need(called == (table == 0 and 0 <= key < 12), "Unexpected call")
        need(called or (value, stop) == (-1, -1), "Unissued response")
        need(valid == (called and stop == STOP and 0 <= value-final*PAYLOAD < 12),
             "Contradictory stop or vocabulary")
        if i == 0:
            need((len(events) == 2) == (valid and not final), "Unexpected second decision")
        choices.append("ABCD"[2*table+relation])
        if called:
            calls.append(choices[-1])
        returned = value if valid and not final else -1
    return ("".join(choices) if len(choices) == 2 else "incomplete",
            "".join(calls) if len(calls) == 2 else "incomplete")


def describe(episodes, raw):
    saved = ScoreRow(raw)
    need(not raw["assisted"] and not raw["shifted"] and raw["cost"]["method"] == "offline_join",
         "Expected ordinary controller decisions")
    counts = defaultdict(lambda: defaultdict(lambda: defaultdict(Counter)))
    consistency = defaultdict(Counter)
    for i, ((gid, views), (ident, flags)) in enumerate(zip(groups(episodes), saved.members.items(), strict=True)):
        seq = gid[2]
        need(gid == ident and seq == gid[3] and seq in PAIRS, "Different episode order")
        issued = []
        for j, (name, (table, start, ops, _)) in enumerate(zip(NAMES, views, strict=True)):
            need((program(ops) == seq) == (name in SAME), "Different instruction edit")
            if name not in SAME:
                continue
            events = raw["events"][6*i+j]
            requested, executed = action_pair(events, start)
            answer = judge(episodes[table], start, ops, events)
            if name == "original":
                need(flags["original"] == answer["path"] and flags["endpoint"] == answer["final"],
                     "Original score drift")
            issued.append(executed)
            out = counts[seq][name]
            out["requested"][requested] += 1
            out["executed"][executed] += 1
            out["termination"][answer["termination"]] += 1
            for flag, pos in answer["flags"].items():
                out["flags"][f"{pos}_{flag}"] += 1
            if executed != "incomplete":
                first, second = events
                fields = maps_for(episodes[table])
                out["second_source"]["returned" if second[3] else "initial"] += 1
                out["correct_first_given_choice"][executed] += int(first[6] == fields[first[2]][start])
                out["second_received_emission"][executed] += int(second[3] == 1 and second[5] == first[6])
                out["second_received_gold_key"][executed] += int(second[5] == fields[ops[0]][start])
                wanted = fields[second[2]][second[5]] + PAYLOAD
                out["correct_final_given_input"][executed] += int(second[4] and second[6:8] == [wanted, STOP])
            out["correct_path"][executed] += int(answer["path"])
            out["correct_endpoint"][executed] += int(answer["final"])
            out["first_error"]["success" if answer["first"] is None else
                               "%d_%s" % answer["first"]] += 1
        same = issued[0] if len(set(issued)) == 1 else "varied"
        consistency[seq][same] += 1
    need(set(counts) == set(PAIRS), "Incomplete binary panel")
    for seq, cases in counts.items():
        need(set(cases) == set(SAME), "Missing same-order views")
        source = raw["scores"][seq]
        n = source["groups"]
        need(sum(consistency[seq].values()) == n, "Incorrect group count")
        for name, case in cases.items():
            need(all(sum(case[k].values()) == n for k in ("requested", "executed", "termination", "first_error"))
                 and sum(case["correct_path"].values()) == source["path_"+name]
                 and sum(case["second_source"].values()) + case["executed"]["incomplete"] == n,
                 "Totals disagree")
        need(sum(cases["original"]["correct_endpoint"].values()) == source["endpoint"], "Endpoint discrepancy")
    return dict(views=counts, same_issued_pair=consistency)


def audit(folder, results):
    """Bind to verified aggregate fingerprints and the unchanged child digests."""
    summary = {}
    for step in READINGS[-2:]:
        marker = folder/f"step-{step}.json"
        need(marker.is_file() and not marker.is_symlink(), "Missing final save")
        meta = json.loads(marker.read_bytes())
        rec = meta["identity"]
        name = f'{rec["seed"]}-binary'
        run = results["runs"][name]
        need(meta["status"] == "COMPLETE" and rec["arm"] == "binary" and rec["experiment"] == "E2"
             and run["seed"] == rec["seed"] and run["parent"] == rec["parent"]
             and run["bank"] == rec["bank"] and run["matched_order"] == rec["order"]
             and meta["run_id"] == folder.name == digest(rec) and meta["step"] == step
             and run["models"][str(step)] == dict(model=meta["model"], pin=meta["sha256"], code=meta["code"]),
             "Different controller")
        child = folder/meta["folder"]
        need(child.parent == folder and not child.is_symlink(), "Wrong child")
        obs = json.loads(stable(child/"observations.json", meta["observations"]))
        need(obs["step"] == step and obs["model"] == meta["model"], "Different reading")
        for panel in ("validation", "fresh"):
            raw = obs["panels"][panel]
            refs = run["fingerprints"][str(step)][panel]
            need(refs == {k: raw[k] for k in ("ids", "decisions")}
                 and run["panels"][panel]["counts"][str(step)] == raw["scores"], "Different responses")
            summary[f"{step}/{panel}"] = describe(validated_bank(panel, True), raw)
    return name, summary


def build(scores, folders):
    rows = {}
    for folder in folders:
        key, value = audit(folder, scores)
        need(key not in rows, "Duplicate seed")
        rows[key] = value
    need(rows and rows.keys() == scores["runs"].keys(), "Missing controller")
    return dict(version="binary-action-pairs-v1", runs=rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("scores", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("ledgers", type=Path, nargs="+")
    args = p.parse_args()
    put(args.output, build(json.loads(args.scores.read_bytes()), args.ledgers))
