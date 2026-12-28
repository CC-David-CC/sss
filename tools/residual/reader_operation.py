"""Verify the operation diagnostic against the nine earlier frozen exchanges."""

import argparse
from hashlib import sha256
from itertools import product
import json
from math import isfinite
from pathlib import Path

from sss.suites.ascii_school.reader_operation import (
    CELLS, CONDITIONS, CRITERIA, NAMES, PLAN, SOURCES, faces, schedule, tests,
)
from .reader_compose import require
from .reader_route_exchange import EDITS, PANELS, counts, rescue, transition
from .reader_substeps_fields import ROOT
from .reader_substeps_lag_loss import csv_bytes


def baseline(folder, job):
    step, seed, arm = job
    require(job in schedule(), "Unexpected state")
    path = folder/f"routes-{seed}-{arm}-{step}.json"
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == SOURCES[seed, arm], "Different exchange evidence")
    base = json.loads(raw)
    require((base["step"], base["seed"], base["arm"]) == job, "Different exchange state")
    return base


def intersection(hist, bits):
    return sum(x for m, x in enumerate(hist) if m & bits == bits)


def validate_joint(panel, n=576):
    cells, changes, patterns = (panel[key] for key in ("cells", "changes", "patterns"))
    pairs = {a+"_to_"+b: (a, b) for x, b, y in tests() for a in (x, y)}
    require(set(changes) == set(pairs), "Missing contrast")
    for label, (a, b) in pairs.items():
        require(set(changes[label]) == set(NAMES), "Incomplete transition")
        for p in NAMES:
            transition(changes[label][p], cells[a][p], cells[b][p], n)
    require(set(patterns) == set(dict(faces())), "Missing joint table")
    for fixed, names in faces():
        require(set(patterns[fixed]) == set(NAMES), "Missing joint instruction")
        for p in NAMES:
            records = patterns[fixed][p]
            require(set(records) == set(CRITERIA), "Missing joint measure")
            for k, hist in records.items():
                require(len(hist) == 64 and all(type(v) is int and v >= 0 for v in hist)
                        and sum(hist) == n, "Invalid joint table")
                for i, name in enumerate(names):
                    require(intersection(hist, 1 << i) == cells[name][p][k], "Changed joint margin")
                for i, j in ((0, 1), (0, 2), (1, 3), (2, 3), (4, 3), (5, 3)):
                    left = changes[names[i]+"_to_"+names[j]][p][k]
                    require(intersection(hist, (1 << i) | (1 << j)) == left["kept"],
                            "Unmatched joint overlap")
            for mask in range(1, 64):
                require(intersection(records["strict"], mask) <= intersection(records["exact"], mask),
                        "Strict intersection exceeds originals")


def verify_panel(panel, reference, n=576):
    cells, times = panel["cells"], panel["seconds"]
    require(panel["calls"] == 8*n and panel["native"] == reference["native"]
            and set(cells) == set(times) == set(CELLS)
            and all(isfinite(v) and v > 0 for v in times.values()), "Missing trial, clock or native replay")
    require(isfinite(panel["replay_s"]) and panel["replay_s"] > 0
            and isfinite(panel["operation_s"]) and panel["operation_s"] >= sum(times.values()),
            "Inconsistent trial timing")
    for first, key, op in CONDITIONS:
        label = first+"_"+key+"_"+op
        programs = cells[label]
        require(set(programs) == set(NAMES), "Incomplete instructions")
        for i, p in enumerate(NAMES):
            trial = programs[p]
            counts(trial, n)
            left = reference["cells"][first+"_"+key][p]
            require(set(trial) == set(left) | {"followed_other"}
                    and type(trial["followed_other"]) is int
                    and 0 <= trial["followed_other"] <= trial["stop"]-trial["exact"],
                    "Invalid opposite operation score")
            if op == "any":
                require(all(trial[k] == v for k, v in left.items()), "Shared exchange drift")
            require(trial["first"] == left["first"], "Operation changed first rank")
            if key == "swapped" or op == "other":
                require(trial["second"] == 0, "Escaped negative mask")
            elif key == "correct" and op == "asked":
                require(trial["second"] == n, "Forced row missed")
            if first == "repeat" and p[0] == p[1]:
                same = cells["self_"+key+"_"+op][p]
                require(all(trial[k] == same[k] for k in
                            ("exact", "stop", "first", "second", "joint", "exact_joint",
                             "margin", "followed_swap", "followed_other"))
                        and all(trial["edits"][k] == same["edits"][k] for k in ("order", "key")),
                        "Changed identity donor")
            for change, flip in (("first", 2), ("alternative", 2), ("second", 1)):
                other = programs[NAMES[i ^ flip]]
                pair = trial["edits"][change]
                require(pair == other["edits"][change] and pair["both"] >=
                        trial["exact"]+other["exact"]-n, "Inconsistent reverse edit")
    validate_joint(panel, n)
    for tag, change in panel["changes"].items():
        if tag.endswith("_any") and "_any_to_" in tag:
            origin = tag[:-4].replace("_any_to_", "_to_")
            require(change == reference["changes"][origin], "Shared transition drift")


def verified(report, job, source):
    require(job in schedule() and job == (report["step"], report["seed"], report["arm"])
            and report["plan"] == PLAN and set(report["scores"]) == set(PANELS)
            and all(report[k] == source[k] for k in
                    ("step", "seed", "arm", "checkpoint", "model", "parent", "panels")),
            "Different model, panel or plan")
    total = report["restore_s"]
    require(isfinite(total) and total > 0, "Missing restore")
    for p in PANELS:
        row = report["scores"][p]
        verify_panel(row, source["scores"][p])
        total += row["replay_s"]+row["operation_s"]
    require(isfinite(report["elapsed"]) and total <= report["elapsed"], "Inconsistent total time")
    return report


def effects(cells):
    """Assess every axis against its own baseline and negative control."""
    for base, target, negative in tests():
        def values(key, p):
            row = cells[key][p]
            return dict(exact=row["exact"], order=row["edits"]["order"]["both"], strict=row["strict"])
        row = dict(target=target, baseline=base, negative=negative)
        for p, other in product(("BA", "AB"), (base, negative)):
            suffix = "_base" if other == base else "_negative"
            prior = values(other, p)
            for k, v in values(target, p).items():
                row[p+"_"+k+suffix] = v-prior[k]
        hit = rescue(dict(target=cells[target]["BA"], baseline=cells[base]["BA"],
                          negative=cells[negative]["BA"]))
        yield dict(**row, passes=hit,
                   strict_pass=min(row["BA_strict_base"], row["BA_strict_negative"]) > 0,
                   ab_loss=min(row["AB_"+k+"_base"] for k in ("exact", "order", "strict")) < 0)


def results(data):
    """Return paired results, shared starts, raw cell counts and transitions."""
    out = {k: [] for k in ("effects", "joint", "totals", "transitions")}
    parts = data["scores"]
    rows = [effects(parts[p]["cells"]) for p in PANELS]
    for readings in zip(*rows, strict=True):
        require(len({tuple(r[k] for k in ("target", "baseline", "negative")) for r in readings}) == 1,
                "Different panel comparison")
        for panel, r in zip(PANELS, readings, strict=True):
            out["effects"].append(dict(panel=panel, **r, both_panels=all(q["passes"] for q in readings),
                                       both_strict=all(q["strict_pass"] for q in readings)))
    for panel in PANELS:
        scores = parts[panel]
        for p in NAMES:
            for name in CELLS:
                r = scores["cells"][name][p]
                flat = {k: v for k, v in r.items() if k not in ("edits", "common")}
                for edit in EDITS:
                    flat.update({edit+"_"+k: v for k, v in r["edits"][edit].items()})
                out["totals"].append(dict(panel=panel, program=p, cell=name, **flat))
            for k in CRITERIA:
                header = dict(panel=panel, program=p, criterion=k)
                for fixed, names in faces():
                    hist = scores["patterns"][fixed][p][k]
                    out["joint"].append(dict(**header, fixed=fixed, base=names[0], both=names[3],
                                             both_pass=intersection(hist, 8),
                                             only_both=sum(hist[8::16]), exclude_wrong=hist[8]))
                for label, changes in scores["changes"].items():
                    out["transitions"].append(dict(**header, comparison=label, **changes[p][k]))
    return out


def tables(folder, exchanges):
    out = {}
    for job in schedule():
        step, seed, arm = job
        path = folder/f"operation-{seed}-{arm}-{step}.json"
        data = verified(json.loads(path.read_bytes()), job, baseline(exchanges, job))
        for table, rows in results(data).items():
            out.setdefault(table, []).extend(dict(step=step, seed=seed, arm=arm, **r) for r in rows)
    require({k: len(v) for k, v in out.items()} ==
            dict(effects=486, joint=1296, totals=1944, transitions=7776), "Incomplete results")
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--exchanges", type=Path, default=ROOT/"route-exchange")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for key, records in tables(args.folder, args.exchanges).items():
        output = args.folder/f"{key}.csv"
        body = csv_bytes(records)
        if args.write:
            with output.open("xb") as f:
                f.write(body)
        require(output.read_bytes() == body, "Changed "+key)
        print(key, len(records))
