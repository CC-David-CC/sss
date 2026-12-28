"""Contrast paired instruction orders and their realized actions in completed E2 screens."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.learned.curriculum import READINGS
from sss.suites.ascii_school.learned.diagnose import NAMES, need
from sss.suites.ascii_school.learned.grading import grade, groups
from sss.suites.ascii_school.learned.ledger import put, stable
from sss.suites.ascii_school.learned.statistics import report_change

from .action_pairs import PAIRS, action_pair
from .instructions import ROOT, validated_bank
from .policies import verified_steps
from .slot_learning import ARMS, PANELS, check_pair


def signature(events, start, ops):
    """Compare decisions without scoring the returned symbol as a controller choice."""
    need(len(ops) == 2 and all(x in (0, 1) for x in ops), "Expected two binary commands")
    _, issued = action_pair(events, start)
    chosen = tuple(tuple(row[1:5]) for row in events)
    expected = ((0, ops[0], 0, 0), (0, ops[1], 1, 1))
    exact = chosen == expected and issued != "incomplete"
    return chosen, issued, exact


def paired_orders(commands):
    """One observation per table and starting key, holding both fixed across AA, AB, BA, BB."""
    need(commands, "No paired instructions")
    counts = Counter()
    diversity = Counter()
    original = {}
    for key, row in commands.items():
        need(set(row) == set(PAIRS), "Unpaired instructions")
        left, right = row["AB"], row["BA"]
        complete = "incomplete" not in (left[1], right[1])
        same = left[0] == right[0]
        both = left[2] and right[2]
        need(not both or (complete and not same), "Conflicting signatures")
        counts["pairs"] += 1
        counts["same_choices"] += same
        counts["same_completed"] += complete and same
        counts["missing_either"] += not complete
        counts["ordered"] += both
        counts["both_issue_AB"] += left[1] == right[1] == "AB"
        counts["both_issue_BA"] += left[1] == right[1] == "BA"
        counts["all_four"] += all(item[2] for item in row.values())
        diversity[str(len({item[0] for item in row.values()}))] += 1
        original[key] = bool(both)
    return dict(counts, distinct_choices=dict(diversity)), original


def inspect(episodes, raw, checked):
    """Regrade the path and demand the intended four decision fields on all six views."""
    need(episodes and all(len(e) == 1 for e in episodes), "Requires single-table readers")
    need(raw["assisted"] is False and raw["shifted"] is False and
         raw["cost"]["method"] == "offline_join", "Expected the unassisted recorded screen")
    grid = list(groups(episodes))
    ids = [gid for gid, _ in grid]
    events = raw["events"]
    need(ids == list(checked.members) and digest(ids) == checked["ids"] == raw["ids"] and
         digest(events) == checked["decisions"] == raw["decisions"], "Mismatched group or call order")
    need(len(events) == 6*len(grid) and
         sum(row[8] for view in events for row in view if len(row) == 10) == raw["cost"]["calls"],
         "Changed call count")
    original = defaultdict(dict)
    hist = {label: Counter() for label in PAIRS}
    groups_ok = {}
    for i, ((table, key, label, tag), views) in enumerate(grid):
        need(label == tag and label in PAIRS and label not in original[table, key], "Duplicate instruction")
        tally = hist[label]
        exact = True
        for j, (name, (_, start, ops, _)) in enumerate(zip(NAMES, views, strict=True)):
            choice, issued, correct = signature(events[6*i+j], start, ops)
            if name == "original":
                original[table, key][label] = (choice, issued, correct)
                tally["issued_"+issued] += 1
                tally["original_commands"] += correct
            elif name == "order":
                tally["same_under_row_reordering"] += choice == original[table, key][label][0]
            tally["views"] += 1
            tally["correct_commands"] += correct
            exact &= correct
        groups_ok[table, key, label, tag] = exact
    scores, marks, _ = grade(episodes, grid, events, "binary")
    need(marks == checked.members and scores == checked["scores"] == raw["scores"], "Changed outcome")
    for gid, ok in groups_ok.items():
        tally = hist[gid[2]]
        strict = marks[gid]["strict"]
        need(not strict or ok, "Strict success requires correct executed commands")
        tally["groups"] += 1
        tally["commands_all_views"] += ok
        tally["strict"] += strict
        tally["failed_despite_commands"] += ok and not strict
    pairs, by_id = paired_orders(original)
    need(pairs["pairs"] == len(episodes)*12, "Incomplete table or key domain")
    return dict(order=pairs, programs=hist), by_id


def turnover(before, after):
    """Account for the same matched starts twice. Two equal totals can mask substitution."""
    need(before and before.keys() == after.keys(), "Changed starting situations")
    need(all(type(x) is bool for row in (before, after) for x in row.values()), "Non-boolean outcome")
    kept = sum(before[k] and after[k] for k in before)
    lost, gained = sum(before.values())-kept, sum(after.values())-kept
    return dict(n=len(before), kept=kept, lost=lost, gained=gained,
                neither=len(before)-kept-lost-gained)


def late_pairs(before, after):
    """Require correct order at both late readings for the exact same table and key."""
    totals = turnover(before, after)
    retained = {key: before[key] and after[key] for key in before}
    need(totals["kept"] == sum(retained.values()), "Inconsistent retained pairs")
    return retained


def compare_orders(control, treatment):
    """Keep all 12 keys together when resampling tables within one reader and panel."""
    turnover(control, treatment)
    keys = defaultdict(set)
    for table, start in control:
        keys[table].add(start)
    need(all(k == set(range(12)) for k in keys.values()), "Partial set of starting keys")
    return report_change(control, treatment)


def panel_data(folder, run, model, step):
    meta = json.loads((folder/f"step-{step}.json").read_bytes())
    path = folder/meta["folder"]
    need(path.parent == folder and not path.is_symlink() and meta["sha256"] == model["pin"]
         and meta["step"] == step and meta["run_id"] == digest(run)
         and meta["code"] == model["code"], "Changed reading")
    row = json.loads(stable(path/"observations.json", meta["observations"]))
    need(row["model"] == model["model"] and row["step"] == step, "Changed observations")
    return row["panels"]


def report(control, treatment):
    """Post hoc diagnostic on one existing pair. Export counts and identities only."""
    folders = (control, treatment)
    inputs = tuple(verified_steps(folder) for folder in folders)
    registry, pins = (json.loads((ROOT/name).read_bytes()) for name in ("controller.json", "slot-pairs.json"))
    seed = check_pair(*inputs, registry, pins)
    result = {}
    matched_arms = {p: [] for p in PANELS}
    for arm, folder, (run, rows, models) in zip(ARMS, folders, inputs, strict=True):
        history = {name: [] for name in PANELS}
        previous = {}
        for step in READINGS:
            data = panel_data(folder, run, models[step], step)
            for panel in PANELS:
                checked = rows[step]["panels"][panel]
                counts, matched = inspect(validated_bank(panel, True), data[panel], checked)
                change = turnover(previous[panel], matched) if step else None
                history[panel].append(dict(step=step, changes=change, **counts))
                if step == READINGS[-1]:
                    matched_arms[panel].append(late_pairs(previous[panel], matched))
                previous[panel] = matched
        result[arm] = dict(run=digest(run), panels=history)
    contrasts = {p: compare_orders(*runs) for p, runs in matched_arms.items()}
    return dict(version=1, seed=seed, method="offline_join", arms=result,
                retained_order_contrast=contrasts, registry=digest(pins))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("control", "treatment", "out"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    data = report(args.control, args.treatment)
    print("Instruction pairs", data["seed"], put(args.out, data))


if __name__ == "__main__":
    main()
