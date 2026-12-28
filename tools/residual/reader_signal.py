"""Audit the five loss forks against the original draws and measured replay."""

import argparse
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import re

from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_signal import (
    EXECUTION, FAMILIAR, LOSSES, NATIVE, OFFSETS, SIGNALS, UPDATE, coincidences, contrasts, source,
)
from sss.suites.ascii_school.reader_substeps import SEEDS, panels
from sss.suites.ascii_school.reader_switch_early import SPLITS, START
from .reader_key_verify import counts, fields
from .reader_switch_early import N, ROOT, panel, verify as verify_early
from .reader_switch_pairs import PINS


def reference(root, seed, parent, child):
    raw = (root/f"switch-early-{seed}.json").read_bytes()
    require(sha256(raw).hexdigest() == PINS[seed], "Wrong reference")
    return verify_early(json.loads(raw), parent, child)["rows"][:len(OFFSETS)]


def check_native(r):
    fields(r, NATIVE)
    counts(r, NATIVE, N)
    require(r["n"] == N and r["symbol"]+r["stop"]-N <= r["exact"] <= min(r["symbol"], r["stop"])
            and r["first_row"]+r["second_row"]-N <= r["joint"] <= min(r["first_row"], r["second_row"]),
            "Impossible native response or ranks")
    # The next key is a permutation of this same set of originals.
    key, order, exact = r["key_both"], r["order_both"], r["exact"]
    require(2*exact-N <= key <= min(exact, r["key_flips"])
            and order <= min(exact, N-r["order_flips"])
            and key+order-exact <= r["three"] <= min(key, order), "Impossible edit or joint count")


def valid_time(t):
    return type(t) in (float, int) and isfinite(t) and t > 0


def check_updates(events, overlaps, baseline):
    require(type(events) is list and len(events) == len(overlaps) == OFFSETS[-1], "Incomplete updates")
    for event, expected in zip(events, overlaps, strict=True):
        fields(event, (*UPDATE, "scale"))
        require(all(type(v) in (float, int) and isfinite(v) and v >= 0 for v in event.values())
                and event["scale"] == min(1., 1./(event["norm"]+1.e-6)), "Invalid loss or clipping")
        require(all(event[k] == v for k, v in expected.items()), "Wrong shifted matches")
    require(all(events[0][k] == baseline[k] for k in LOSSES), "Initial losses differ")


def check_reading(row, prior, control, expected, signal):
    fields(row, ("model", "scores", "native", "step", "offset", "train_s", "probe_s", "rng"))
    first = prior is None
    require(re.fullmatch("[0-9a-f]{64}", row["model"]) and valid_time(row["probe_s"])
            and (row["train_s"] == 0 if first else
                 valid_time(row["train_s"]) and row["train_s"] > prior["train_s"]),
            "Invalid model or timing")
    require(isinstance(row["rng"], list) and len(row["rng"]) == 2
            and all(re.fullmatch("[0-9a-f]{64}", s) for s in row["rng"])
            and row["rng"] == control["rng"], "RNG mismatch")
    if first or signal == "both":
        require(row["model"] == expected["model"] and row["scores"] == expected["scores"],
                "Diverged from original replay")
    if first:
        require(row["native"] == control["native"], "Different native start")
    fields(row["scores"], SPLITS)
    fields(row["native"], SPLITS)
    for split in SPLITS:
        panel(row["scores"][split], split, None if first else prior["scores"][split])
        native = row["native"][split]
        fields(native, FAMILIAR)
        for r in native.values():
            check_native(r)


def totals(row, split):
    ba = row["scores"][split]["programs"]["BA"]["arms"]
    free = ba["self_full"]
    return dict(b_returned=free["first"], true_a=ba["true"]["both"],
                path=free["both"], strict=free["path_strict"],
                **{p: row["native"][split][p]["exact"] for p in FAMILIAR})


def check_pairs(pairs, grid, *, schedule=contrasts):
    require(isinstance(pairs, list), "Missing pairs")
    kept = {}
    for r, pair in zip(pairs, schedule(), strict=True):
        fields(r, (*pair, "kept", "gained", "lost"))
        counts(r, ("kept", "gained", "lost"), N)
        require(all(r[k] == v for k, v in pair.items()), "Crossed paired contrast")
        sig = r["panel"], r["offset"]
        start, end = r["before"], r["after"]
        metric = r["metric"]
        a, b = (grid[s, *sig][metric] for s in (start, end))
        require(a == r["kept"]+r["lost"] and b == r["kept"]+r["gained"]
                and a+r["gained"] <= N and (r["offset"] or a == b == r["kept"]),
                "Wrong matched totals")
        kept[start, end, *sig, metric] = r["kept"]
        if metric in ("path", "strict"):
            # For each arm a path is the intersection of B and true A.
            inputs = [kept[start, end, *sig, m] for m in ("b_returned", "true_a")]
            path = kept[start, end, *sig, "path"]
            require(sum(inputs)-N <= path <= min(inputs) and r["kept"] <= path,
                    "Inconsistent matched paths")


def check(report, pins, reference_rows, overlaps):
    fields(report, (*pins, "early", "arms", "pairs", "timing", "elapsed", "peak"))
    require(all(report[k] == v for k, v in pins.items()) and report["early"] == PINS[pins["seed"]],
            "Unregistered source")
    arms = report["arms"]
    fields(arms, SIGNALS)
    fields(report["timing"], ("setup", "load", "split", "verify"))
    times = list(report["timing"].values())
    grid = {}
    for name in EXECUTION:
        arm = arms[name]
        fields(arm, ("rows", "updates", "restore_s"))
        check_updates(arm["updates"], overlaps, arms["both"]["updates"][0])
        prior = None
        times.append(arm["restore_s"])
        for k, row, baseline, ref in zip(OFFSETS, arm["rows"], arms["both"]["rows"], reference_rows, strict=True):
            require(row["offset"] == k and row["step"] == START+k, "Wrong reading")
            check_reading(row, prior, baseline, ref, name)
            for split in SPLITS:
                grid[name, split, k] = totals(row, split)
            times.append(row["probe_s"])
            prior = row
        times.append(prior["train_s"])
    check_pairs(report["pairs"], grid)
    require(all(valid_time(t) for t in times) and valid_time(report["elapsed"])
            and sum(times) <= report["elapsed"] <= 900
            and type(report["peak"]) is int and report["peak"] > 0, "Invalid resource accounting")
    return report


def verify(report, root=ROOT):
    seed = report["seed"]
    require(seed in SEEDS, "Unregistered reader")
    pins, parent, child, cases, batches = source(root, seed, panels())
    overlaps = [coincidences([cases[i] for i in ids]) for ids in batches]
    return check(report, pins, reference(root, seed, parent, child), overlaps)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("file", type=Path)
    cli.add_argument("--root", type=Path, default=ROOT)
    args = cli.parse_args()
    result = verify(json.loads(args.file.read_bytes()), args.root)
    print(result["seed"], len(result["arms"]), len(result["pairs"]), result["elapsed"])
