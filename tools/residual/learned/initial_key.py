"""Post hoc E2 diagnostic. Do the twelve starting keys explain command variation?"""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.learned.curriculum import READINGS
from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.grading import groups
from sss.suites.ascii_school.learned.ledger import put, stable

from .action_pairs import action_pair
from .instructions import ROOT, validated_bank
from .policies import verified_steps
from .slot_learning import ARMS, PANELS, check_pair, replay


def correct(calls):
    """Both operations, both input registers and both stop decisions were requested."""
    return calls == ((0, 1, 0, 0), (0, 0, 1, 1))


def by_key(samples, tables):
    """Each row has a command trace, its changed-key edit and two success flags."""
    rows = {}
    for table, key, original, changed, passed, strict in samples:
        need((table, key) not in rows and table in range(tables) and key in range(12), "Repeated start")
        need(not strict or passed, "Illegal group")
        rows[table, key] = original, changed, passed, strict
    need(tables > 0 and len(rows) == 12*tables, "Missing key")
    choices = defaultdict(set)
    by_start = Counter()
    joined = Counter()
    for (table, key), (original, changed, passed, strict) in rows.items():
        need(changed == rows[table, (key+1) % 12][0], "Changed-key and original command mismatch")
        choices[key].add(original)
        by_start[key] += correct(original)
        pair = correct(original) and correct(changed)
        need((not passed or correct(original)) and (not strict or pair), "Bad command success")
        joined["requested_BA"] += correct(original)
        joined["changed_key_also"] += pair
        joined["lost_to_key"] += correct(original) and not pair
        joined["further_losses"] += pair and not strict
        joined["strict"] += strict
        joined["original_path"] += passed
    # No episode or answer identifiers are exported.
    all_correct = {k for k in choices if by_start[k] == tables}
    return dict(n=len(rows), keys=len(choices), tables=tables,
                distinct_commands=len(set.union(*choices.values())),
                invariant_keys=sum(len(v) == 1 for v in choices.values()),
                correct_every_table=len(all_correct),
                correct_some_tables=sum(0 < v < tables for v in by_start.values()),
                commands_per_key=sorted(by_start.values()), **joined), all_correct


def panel(folder, step, name, checked, attention):
    replay(folder, step, name, checked, attention)
    meta = json.loads((folder/f"step-{step}.json").read_bytes())
    raw = json.loads(stable(folder/meta["folder"]/"observations.json", meta["observations"]))
    events = raw["panels"][name]["events"]
    episodes = validated_bank(name, True)
    need(len(episodes) == 48 and digest(events) == checked["decisions"], "Changed panel")
    samples = []
    for i, (identity, edits) in enumerate(groups(episodes)):
        table, key, op, label = identity
        if op != "BA":
            continue
        commands = []
        for j in (0, 1):
            t, k, program, order = edits[j]
            need((t, k, program, order, label) == (table, (key+j) % 12, (1, 0), 0, "BA"),
                 "Unexpected request layout")
            trace = events[6*i+j]
            action_pair(trace, k)
            commands.append(tuple(tuple(a[1:5]) for a in trace))
        flags = checked.members[identity]
        samples.append((table, key, *commands, flags["original"], flags["strict"]))
    return by_key(samples, len(episodes))


def audit(control, treatment):
    runs = (verified_steps(control), verified_steps(treatment))
    registry, pins, readers = (json.loads((ROOT/f"{name}.json").read_bytes()) for name in
                               ("controller", "slot-pairs", "parents"))
    seed = check_pair(*runs, registry, pins)
    parent, = [r for r in readers if r["seed"] == seed and r["schedule"] == "p4_fields"
               and r["step"] == 49152 and r["parameters"] == 30451712]
    need(parent["checkpoint"] == runs[0][0]["parent"], "Wrong parent")
    result = dict(version=1, seed=seed, parent=parent["checkpoint"], reader=parent["model"],
                  source="offline E2 development regrade", arms={})
    for arm, folder, (run, rows, _) in zip(ARMS, (control, treatment), runs, strict=True):
        series, previous = [], {}
        for step in READINGS[1:]:
            point, common = dict(step=step), []
            for name in PANELS:
                checked = rows[step]["panels"][name]
                stats, held = panel(folder, step, name, checked, rows[step].get("attention", {}).get(name))
                if name in previous:
                    old = previous[name]
                    stats.update(kept=len(held & old), gained=len(held-old), lost=len(old-held))
                previous[name] = held
                common.append(held)
                point[name] = stats
            point["correct_keys_both_panels"] = len(set.intersection(*common))
            series.append(point)
        result["arms"][arm] = dict(run=digest(run), series=series)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("control", "treatment", "out"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(put(args.out, audit(args.control, args.treatment)))
