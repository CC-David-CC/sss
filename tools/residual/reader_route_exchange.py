"""Audit frozen route changes and preserve both arms of every paired contrast."""

import argparse
import json
from math import isfinite
from pathlib import Path
import sys

from sss.suites.ascii_school.reader_route_exchange import (
    CONDITIONS, FIRST, NAMES, PLAN, STEPS, contrasts, rescue, schedule,
)
from .reader_ba_diagnostic import locations
from .reader_compose import check_score, require
from .reader_substeps_lag_loss import csv_bytes
from .reader_substeps_row_report import blocks

PANELS = ("validation", "fresh")
EDITS = ("key", "order", "first", "second", "alternative")
CONTRASTS = {"_".join(a)+"_to_"+"_".join(b): ("_".join(a), "_".join(b)) for a, b in contrasts()}


def counts(row, n):
    check_score(row, n, False)
    require(set(row["edits"]) == set(EDITS) and isfinite(row["margin"])
            and 0 <= row["followed_swap"] <= row["stop"]-row["exact"]
            and max(0, row["first"]+row["second"]-n) <= row["joint"]
            <= min(row["first"], row["second"]) <= n
            and max(0, row["joint"]+row["exact"]-n) <= row["exact_joint"]
            <= min(row["joint"], row["exact"]), "Invalid route or response")


def transition(pair, a, b, n):
    require(set(pair) == {"exact", "strict"}, "Different criteria")
    for key, change in pair.items():
        require(set(change) == {"kept", "lost", "gained"}
                and all(type(x) is int and x >= 0 for x in change.values())
                and sum(change.values()) <= n and change["kept"]+change["lost"] == a[key]
                and change["kept"]+change["gained"] == b[key], "Unmatched transition")
    require(pair["strict"]["kept"] <= pair["exact"]["kept"], "Strict overlap exceeds exact")


def verify_panel(panel, reference, n=576):
    cells = panel["cells"]
    require(panel["calls"] == 8*n and set(cells) == {"_".join(job) for job in CONDITIONS}
            and set(panel["seconds"]) == set(cells)
            and all(isfinite(t) and t > 0 for t in panel["seconds"].values()), "Missing cell or clock")
    for name, programs in cells.items():
        first, second = name.split("_")
        require(set(programs) == set(NAMES), "Missing instruction")
        for i, program in enumerate(NAMES):
            r = programs[program]
            counts(r, n)
            if first in ("row", "wrong"):
                require(r["first"] == (n if first == "row" else 0), "Wrong first control")
            require(r["first"] == cells[first+"_free"][program]["first"], "Second key changed first rank")
            if second == "swapped":
                require(r["second"] == 0, "Second read escaped swap")
            if first == "repeat":
                require(r["first"] == cells["self_free"][program[0]*2]["first"], "Different donor rank")
                if program[0] == program[1]:
                    base = cells["self_"+second][program]
                    require(all(base[k] == r[k] for k in ("exact", "stop", "margin", "first", "second",
                                                           "joint", "exact_joint", "followed_swap"))
                            and all(base["edits"][k] == r["edits"][k] for k in ("key", "order")),
                            "Changed identity donor")
            # Each second or first edit has its reverse in another program.
            # Alternative paths also bijectively change the starting key.
            for edit, mask in (("first", 2), ("alternative", 2), ("second", 1)):
                other = programs[NAMES[i ^ mask]]
                require(r["edits"][edit] == other["edits"][edit]
                        and r["edits"][edit]["both"] >= r["exact"]+other["exact"]-n,
                        "Inconsistent reverse intervention")

    for group, programs in (("familiar", ("AA", "AB", "BB")), ("omitted", ("BA",))):
        source = reference["cells"][group]
        native = source["stages"][-1]
        rank = locations(source, "native")
        results = [cells["self_free"][p] for p in programs]
        for key in ("exact", "stop", "strict"):
            require(sum(r[key] for r in results) == native[key], "Changed native totals")
        for key, label in (("first", "first"), ("second", "second"), ("joint", "both"),
                           ("exact_joint", "exact_both")):
            require(sum(r[key] for r in results) == rank[label], "Changed native ranks")
        for edit in EDITS:
            for k in ("both", "flips"):
                require(sum(r["edits"][edit][k] for r in results) == native["edits"][edit][k],
                        "Changed native edits")
        require(source["controls"]["solver"]["strict"] == n*len(programs)
                and source["controls"]["blind"]["strict"] == 0, "Missing anchor")

    require(set(panel["changes"]) == set(CONTRASTS), "Missing contrast")
    for key, (a, b) in CONTRASTS.items():
        changes = panel["changes"][key]
        require(set(changes) == set(NAMES), "Missing paired outcome")
        for p in NAMES:
            transition(changes[p], cells[a][p], cells[b][p], n)


def effects(cells):
    for target, baseline, negative in (
        ("repeat_free", "self_free", "shift_free"),
        ("row_free", "self_free", "wrong_free"),
        *((f+"_correct", f+"_free", f+"_swapped") for f in FIRST),
    ):
        def delta(program, measure):
            def read(arm):
                r = cells[arm][program]
                return r["exact"] if measure == "exact" else r["edits"]["order"]["both"]
            return read(target)-read(baseline)
        passed = rescue({k: cells[v]["BA"] for k, v in
                         (("target", target), ("baseline", baseline), ("negative", negative))})
        out = {p+"_"+k: delta(p, k) for p in ("BA", "AB") for k in ("exact", "order")}
        yield dict(target=target, baseline=baseline, negative=negative, **out, passes=passed,
                   ab_loss=min(out["AB_exact"], out["AB_order"]) < 0)


def verified(data, job, block):
    step, seed, arm = job
    cfg, row = block["design"], block["rows"][-1]
    require((data["step"], data["seed"], data["arm"]) == job and job in schedule()
            and cfg["seed"] == seed and cfg.get("presentation", {}).get("arm", "original") == arm
            and row["step"] == step and row["model"] == data["model"]
            and cfg["parent"] == data["parent"] and block["sha256"] == data["checkpoint"]
            and data["plan"] == PLAN and data["panels"] == cfg["panels"]
            and set(data["scores"]) == set(PANELS), "Different checkpoint or panel")
    total = data["restore_s"]
    require(total > 0, "Missing restore time")
    for panel in PANELS:
        part = data["scores"][panel]
        verify_panel(part, row["scores"][panel]["native"])
        require(part["replay_s"] > 0 and part["exchange_s"] >= sum(part["seconds"].values()),
                "Inconsistent panel timing")
        total += part["exchange_s"]+part["replay_s"]
    require(isfinite(data["elapsed"]) and total <= data["elapsed"], "Missing elapsed time")


def summary(folder, end):
    grid = blocks(end)
    for job in schedule():
        step, seed, arm = job
        if step > end:
            continue
        data = json.loads((folder/f"routes-{seed}-{arm}-{step}.json").read_bytes())
        verified(data, job, grid[seed, arm, step])
        rows = {panel: list(effects(data["scores"][panel]["cells"])) for panel in PANELS}
        for a, b in zip(*rows.values(), strict=True):
            require(a["target"] == b["target"], "Unmatched panels")
            for panel, result in zip(PANELS, (a, b), strict=True):
                yield dict(step=step, seed=seed, arm=arm, panel=panel,
                           **result, both_panels=a["passes"] and b["passes"])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("end", choices=STEPS, type=int)
    args = cli.parse_args()
    sys.stdout.buffer.write(csv_bytes(list(summary(args.folder, args.end))))
