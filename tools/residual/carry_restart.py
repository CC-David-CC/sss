"""Audit equivalent observations from a split and a continuous hardware pilot."""

import argparse
import json
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.residual_report import read, require
from sss_integration.ascii_carry_study import committed
from sss_integration.ascii_residual import fingerprint


def numerical(folder):
    config = read(folder / "config.json")
    require(config["arm"] == "F" and config["seed"] == 4201, "Expected the FP32 pilot")
    head, state = committed(folder, digest(config))
    require(head["round"] == 258, "Need two complete rounds")
    meta = state.pop("meta")
    # Runtime fields, and the record digest binding them, vary between attempts.
    meta.pop("seconds")
    meta.pop("chain")
    result = {
        "config": digest(config),
        "cursor_and_outcomes": digest(meta),
        "initial": digest(read(folder / "conversion.json")),
    }
    for name, part in state.items():
        result[name] = fingerprint(part)
    for i in (257, 258):
        record = read(folder / f"r{i:06d}" / "assessment.json")
        for k in (
            "seconds",
            "training_tps",
            "decode_tps",
            "training_peak",
            "evaluation_peak",
            "peak",
        ):
            del record["row"][k]
        for k in (
            "device_interval_seconds",
            "observer_cpu_dispatch_seconds",
            "peak_reserved",
        ):
            del record["feedback"][k]
        train = read(folder / f"r{i:06d}" / "training.json")
        for k in ("seconds", "peak_bytes"):
            del train[k]
        result[f"round_{i}"] = digest([record, train])
    return result, head["sha256"]


def compare(root):
    split, a = numerical(root / "carry-split-F")
    continuous, b = numerical(root / "carry-continuous-F")
    require(split == continuous, "Split and uninterrupted training disagree")
    return {
        "seed": 4201,
        "arm": "F",
        "split_after": 257,
        "verified_through": 258,
        "split_checkpoint": a,
        "continuous_checkpoint": b,
        "matched": split,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("report", type=Path)
    args = p.parse_args()
    result = compare(args.root)
    with args.report.open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
