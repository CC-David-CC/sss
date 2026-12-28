"""Check optimizer forks against the exact prior answer-only run and each other."""

import argparse
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import re

from sss.suites.ascii_school.reader_coast import (
    ARMS, OFFSETS, PARAMETERS, PINS, SPLITS, START, contrasts, optimizer_step, source,
)
from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_signal import coincidences
from sss.suites.ascii_school.reader_substeps import panels
from .reader_key_verify import fields
from .reader_signal import (
    ROOT, check_pairs, check_reading, check_updates, totals, valid_time, verify as verify_signal,
)

# Digest of all 53 ordered named_parameters keys in the full-size reader.
ACTIVE = "12226b8bf7c8a17f7d86690566db761853c4cdd945a120b3131801a8e4c45adf"
EXTRA = ("opt_step", "displacement", "relative")


def reference(root, seed):
    raw = (root/f"signal-{seed}.json").read_bytes()
    require(sha256(raw).hexdigest() == PINS[seed], "Different answer-only source")
    return verify_signal(json.loads(raw), root)["arms"]["answer"]


def unchanged(row, initial):
    require(row["model"] == initial["model"] and row["native"] == initial["native"],
            "Frozen model or familiar answers changed")
    for panel in SPLITS:
        new, old = row["scores"][panel], initial["scores"][panel]
        require(new["operations"] == old["operations"], "Frozen single read changed")
        for name, p in new["programs"].items():
            base = old["programs"][name]
            require(p["joint"] == base["joint"], "Frozen paths changed")
            for mode, arm in p["arms"].items():
                require({k: v for k, v in arm.items() if k != "change"} == base["arms"][mode]
                        and all(t["lost"] == t["gained"] == 0 for t in arm["change"].values()),
                        "Frozen edits or transitions changed")


def check_distance(row, name, norm, initial):
    d, ratio, k = row["displacement"], row["relative"], row["offset"]
    require(all(type(v) in (int, float) and isfinite(v) and v >= 0 for v in (d, ratio))
            and ratio == d/norm and (d == 0) == (row["model"] == initial["model"]),
            "Invalid displacement")
    if name == "decay":
        # Allow float32 rounding of the shrinkage factor and each repeated product.
        require(abs(ratio-(1-(1-3.e-6)**k)) <= 1.2e-7*k, "Wrong shrinkage")
    if name == "frozen" and k:
        unchanged(row, initial)


def check(report, pins, anchor, overlaps):
    fields(report, (*pins, "restart", "parent_norm", "arms", "pairs", "timing", "elapsed", "peak"))
    require(all(report[k] == v for k, v in pins.items()), "Different practice or parent")
    restart = report["restart"]
    fields(restart, ("split", "step", "model"))
    require(restart["split"] == START+1 and restart["step"] == START+2
            and re.fullmatch("[0-9a-f]{64}", restart["model"]), "Wrong answer split")
    norm = report["parent_norm"]
    require(type(norm) is float and isfinite(norm) and norm > 0, "Invalid parent norm")
    fields(report["arms"], ARMS)
    fields(report["timing"], ("setup", "load", "split", "verify"))
    times = list(report["timing"].values())
    grid = {}
    for name in ARMS:
        arm = report["arms"][name]
        fields(arm, ("rows", "updates", "restore_s", "active", "active_count"))
        require(arm["active"] == ACTIVE and type(arm["active_count"]) is int
                and arm["active_count"] == PARAMETERS, "Wrong active parameter set")
        check_updates(arm["updates"], overlaps, anchor["updates"][0])
        require(arm["updates"][0] == anchor["updates"][0], "Different initial gradients or losses")
        if name == "answer":
            require(arm["updates"] == anchor["updates"], "Different answer prefix")
        times.append(arm["restore_s"])
        prior = None
        for k, row, ref in zip(OFFSETS, arm["rows"], anchor["rows"], strict=True):
            fields(row, (*ref, *EXTRA))
            require(row["offset"] == k and row["step"] == START+k and type(row["opt_step"]) is int
                    and row["opt_step"] == optimizer_step(name, k), "Wrong exposure or optimizer step")
            base = {key: row[key] for key in ref}
            check_reading(base, prior, ref, ref, name)
            if name == "answer":
                require(all(row[key] == ref[key] for key in ("model", "scores", "native", "rng")),
                        "Different answer observation")
            check_distance(row, name, norm, anchor["rows"][0])
            for panel in SPLITS:
                grid[name, panel, k] = totals(row, panel)
            times.append(row["probe_s"])
            prior = row
        times.append(prior["train_s"])
    check_pairs(report["pairs"], grid, schedule=contrasts)
    require(all(valid_time(t) for t in times) and valid_time(report["elapsed"])
            and sum(times) <= report["elapsed"] <= 900
            and type(report["peak"]) is int and report["peak"] > 0, "Invalid resource accounting")
    return report


def verify(report, root=ROOT):
    seed = report["seed"]
    pins, _, _, cases, batches = source(root, seed, panels())
    overlaps = [coincidences([cases[i] for i in ids]) for ids in batches]
    return check(report, pins, reference(root, seed), overlaps)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("file", type=Path)
    cli.add_argument("--root", type=Path, default=ROOT)
    args = cli.parse_args()
    result = verify(json.loads(args.file.read_bytes()), args.root)
    print(result["seed"], len(result["arms"]), len(result["pairs"]), result["elapsed"])
