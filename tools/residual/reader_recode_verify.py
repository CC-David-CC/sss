"""Bind a complete field crossing to the same two snapshots and all three lesson histories."""

import argparse
from itertools import product
import json
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_rehearse import ARMS, ASSISTED, SEEDS, SPLITS
from .reader_key_verify import fields
from .reader_prefer_verify import read, source
from .reader_recode_checks import verify_panel
from .reader_rehearse import verify as original
from .reader_signal import valid_time
from .reader_switch_early import ROOT

PLAN = "9153372cd3fb1bcea0ad8147ebd4e44077ced8805df7aea3b78e57e08d210ff0"
STACK = dict(torch="2.7.1+cu118", device="cuda", precision="fp32", deterministic=True, batch=32,
             requests_per_prompt=384, forward_batches=120)
CLOCKS = ("setup", "restore", *(p+"_"+s for p, s in product(SPLITS, ("setup", "decode", "score"))),
          "integrity")


def protocol(root):
    require(file_sha256(root.parents[1]/"SUBSTEPS-RECODE.md") == PLAN, "Changed field crossing")


def pins(reference):
    return dict(seed=reference["seed"], reference=digest(reference), stack=STACK.copy(), plan=PLAN)


def checked(record, reference, arm, offset):
    original_state, row = source(reference, arm, offset)
    fields(record, (*original_state, "timing", "elapsed", "peak", "scores"))
    require(digest({k: record[k] for k in original_state}) == digest(original_state),
            "Different snapshot")
    fields(record["timing"], CLOCKS)
    times = record["timing"].values()
    require(all(map(valid_time, times)) and valid_time(record["elapsed"])
            and sum(times) <= record["elapsed"] and type(record["peak"]) is int and record["peak"] > 0,
            "Invalid resource counts")
    fields(record["scores"], SPLITS)
    for p in SPLITS:
        verify_panel(record["scores"][p], row["scores"][p])
    return record


def bound(report, label, fixed):
    fields(report, (*fixed, label))
    require(digest({k: report[k] for k in fixed}) == digest(fixed), "Wrong source or stack")


def verify(report, reference):
    """The supplied reference must already have passed the rehearsal verifier."""
    bound(report, "arms", pins(reference))
    fields(report["arms"], ARMS)
    for arm, pair in report["arms"].items():
        require(type(pair) is list and len(pair) == len(ASSISTED), "Wrong state count")
        for offset, r in zip(ASSISTED, pair, strict=True):
            checked(r, reference, arm, offset)
    return report


def join(parts, reference):
    fixed = pins(reference)
    states = {}
    for part in parts:
        bound(part, "record", fixed)
        r = part["record"]
        k = r["arm"], r["offset"]
        require(k not in states, "Duplicate reading")
        states[k] = r
    require(set(states) == set(product(ARMS, ASSISTED)), "Incomplete crossing")
    arms = {a: [states[a, t] for t in ASSISTED] for a in ARMS}
    return verify(dict(**fixed, arms=arms), reference)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("seed", type=int, choices=SEEDS)
    cli.add_argument("files", nargs="+", type=Path)
    cli.add_argument("--root", type=Path, default=ROOT)
    cli.add_argument("--public", action="store_true")
    args = cli.parse_args()
    protocol(args.root)
    ref = original(read(args.root/f"rehearse-{args.seed}.json"), root=args.root)
    require(ref["seed"] == args.seed, "Different reference")
    if args.public:
        require(len(args.files) == 1, "One report required")
        verify(read(args.files[0]), ref)
        print("Verified RECODE", args.seed)
    else:
        print(json.dumps(join(map(read, args.files), ref), allow_nan=False, separators=(",", ":")))
