"""Verify timing, retained starts, matched exposures and the earlier answer trajectory."""

import argparse
import json
from math import isfinite
from pathlib import Path
import re

from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_prevention import (
    ARMS, OFFSETS, SPLITS, WINDOW, applied, contrasts, history_grid, lag_contrasts, source,
)
from sss.suites.ascii_school.reader_signal import LOSSES, UPDATE, coincidences
from sss.suites.ascii_school.reader_substeps import panels
from sss.suites.ascii_school.reader_switch_early import START
from .reader_coast import reference
from .reader_key_verify import counts, fields
from .reader_signal import (
    N, ROOT, check_pairs, check_reading, check_updates, totals, valid_time,
)


def changes(scores):
    return {panel: {name: {mode: item["change"] for mode, item in program["arms"].items()}
                    for name, program in record["programs"].items()}
            for panel, record in scores.items()}


def match_anchor(row, ref):
    """Transitions may cover a shorter interval in the new schedule."""
    require(all(row[k] == ref[k] for k in ("model", "rng", "native", "step", "offset")),
            "Different sham observation")
    for panel in SPLITS:
        new, old = (r["scores"][panel] for r in (row, ref))
        require(new["operations"] == old["operations"], "Different sham single reads")
        for name, p in new["programs"].items():
            q = old["programs"][name]
            require(p["joint"] == q["joint"], "Different sham handoff")
            for mode, item in p["arms"].items():
                other = q["arms"][mode]
                require(all(item[k] == v for k, v in other.items() if k != "change"),
                        "Different sham caller")


def update_check(name, arm, overlaps, anchor, sham):
    base = []
    for t, r in enumerate(arm["updates"], 1):
        fields(r, (*UPDATE, "scale", "field", "applied"))
        v = r["field"]
        require(r["applied"] is applied(name, t) and
                (type(v) in (float, int) and isfinite(v) and v >= 0 if t <= 2*WINDOW else v is None),
                "Wrong rehearsal dose or field loss")
        base.append({k: v for k, v in r.items() if k not in ("field", "applied")})
    check_updates(base, overlaps, anchor["updates"][0])
    if name == "sham":
        require(base == anchor["updates"], "Different sham update")
    if name.endswith("late"):
        require(base[:WINDOW] == anchor["updates"][:WINDOW]
                and arm["prefix_models"] == sham["prefix_models"], "Delayed intervention leaked")
    if name == "late":
        require(arm["updates"][:WINDOW] == sham["updates"][:WINDOW], "Different inactive field data")
    require(all(base[0][k] == anchor["updates"][0][k] for k in LOSSES), "Different first loss")


def check_histories(records, grid, observed):
    """Recount success marginals and transitions from the binary history histogram."""
    require(isinstance(records, list), "Missing histories")
    for r, key in zip(records, history_grid(), strict=True):
        fields(r, (*key, "counts"))
        require(all(r[k] == v for k, v in key.items()), "Crossed histories")
        values = r["counts"]
        require(type(values) is list and len(values) == 1 << len(OFFSETS)
                and all(type(x) is int and 0 <= x <= N for x in values) and sum(values) == N,
                "Invalid success history")
        arm, panel, metric = r["arm"], r["panel"], r["metric"]
        for j, k in enumerate(OFFSETS):
            hits = sum(v for code, v in enumerate(values) if code & (1 << j))
            require(hits == grid[arm, panel, k][metric], "Different history marginal")
            if j and metric in ("path", "strict"):
                event = "original" if metric == "path" else "strict"
                kept = sum(v for code, v in enumerate(values) if ((code >> (j-1)) & 3) == 3)
                require(kept == observed[arm, panel, k][event]["kept"], "Different history transitions")


def check_lags(records, grid):
    require(isinstance(records, list), "Missing equal-lag comparisons")
    kept = {}
    for r, pair in zip(records, lag_contrasts(), strict=True):
        fields(r, (*pair, "kept", "gained", "lost"))
        counts(r, ("kept", "gained", "lost"), N)
        require(all(r[k] == v for k, v in pair.items()), "Crossed withdrawal times")
        metric = r["metric"]
        a, b = (grid[r[side], r["panel"], r[side+"_offset"]][metric] for side in ("before", "after"))
        require(r["kept"]+r["lost"] == a and r["kept"]+r["gained"] == b
                and a+r["gained"] <= N, "Invalid equal-lag counts")
        kept[metric] = r["kept"]
        if metric in ("path", "strict"):
            x, y = kept["b_returned"], kept["true_a"]
            require(x+y-N <= kept["path"] <= min(x, y) and kept[metric] <= kept["path"],
                    "Invalid lag intersection")


def check(report, pins, anchor, overlaps):
    fields(report, (*pins, "restart", "anchor_changes", "arms", "pairs", "histories", "lag_pairs",
                    "timing", "elapsed", "peak"))
    require(all(report[k] == v for k, v in pins.items()), "Unregistered input")
    sham = report["arms"]["sham"]
    fields(report["arms"], ARMS)
    fields(report["timing"], ("setup", "load", "split", "verify"))
    clock = list(report["timing"].values())
    anchors = {r["offset"]: r for r in anchor["rows"]}
    require(report["anchor_changes"] == [changes(r["scores"]) for r in anchor["rows"][1:]],
            "Anchor intervals changed")
    grid, observed = {}, {}
    for name in ARMS:
        arm = report["arms"][name]
        fields(arm, ("rows", "updates", "restore_s", "prefix_models"))
        models = arm["prefix_models"]
        require(isinstance(models, list) and len(models) == WINDOW
                and all(re.fullmatch("[0-9a-f]{64}", h) for h in models), "Wrong model prefix")
        update_check(name, arm, overlaps, anchor, sham)
        clock.append(arm["restore_s"])
        prior = None
        for k, row, same in zip(OFFSETS, arm["rows"], sham["rows"], strict=True):
            require(row["offset"] == k and row["step"] == START+k
                    and (not 0 < k <= WINDOW or row["model"] == models[k-1]), "Wrong reading")
            check_reading(row, prior, same, anchors[0], name)
            if name == "sham" and k in anchors:
                match_anchor(row, anchors[k])
                if k in (1, 8):
                    require(row["scores"] == anchors[k]["scores"], "Different initial transitions")
            if name.endswith("late") and k <= WINDOW:
                require(all(row[key] == same[key] for key in ("model", "scores", "native")),
                        "Different inactive readings")
            for panel in SPLITS:
                grid[name, panel, k] = totals(row, panel)
                if k:
                    observed[name, panel, k] = row["scores"][panel]["programs"]["BA"]["arms"]["self_full"]["change"]
            clock.append(row["probe_s"])
            prior = row
        clock.append(prior["train_s"])
    require(report["restart"] == dict(split=START+1, step=START+2, model=sham["prefix_models"][1]),
            "Different answer restart")
    for arm, ref in (("early", "sham"), ("swap_early", "swap_late")):
        require(report["arms"][arm]["updates"][0]["field"] == report["arms"][ref]["updates"][0]["field"],
                "Different first rehearsal loss")
    check_pairs(report["pairs"], grid, schedule=contrasts)
    for r in report["pairs"]:
        if r["offset"] <= WINDOW and {r["before"], r["after"]} <= {"sham", "late", "swap_late"}:
            require(r["lost"] == r["gained"] == 0, "Different inactive starts")
    check_lags(report["lag_pairs"], grid)
    check_histories(report["histories"], grid, observed)
    require(all(valid_time(t) for t in clock) and valid_time(report["elapsed"])
            and sum(clock) <= report["elapsed"] <= 900 and type(report["peak"]) is int
            and report["peak"] > 0, "Wrong cost accounting")
    return report


def verify(report, root=ROOT):
    seed = report["seed"]
    pins, _, _, cases, batches, _ = source(root, seed, panels())
    overlaps = [coincidences([cases[i] for i in ids]) for ids in batches]
    return check(report, pins, reference(root, seed), overlaps)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("file", type=Path)
    cli.add_argument("--root", type=Path, default=ROOT)
    args = cli.parse_args()
    result = verify(json.loads(args.file.read_bytes()), args.root)
    print(result["seed"], len(result["arms"]), len(result["pairs"]), result["elapsed"])
