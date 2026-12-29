"""Verify a complete frozen-reader spelling comparison on one REHEARSE seed."""

import argparse
import json
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_rehearse import ARMS, ASSISTED, SEEDS, SPLITS, START, assigned
from .reader_key_verify import fields
from .reader_prefer_checks import verify_panel
from .reader_rehearse import verify as original
from .reader_relabel_tables import unique
from .reader_signal import valid_time
from .reader_switch_early import ROOT

PLAN = "2cf1dc1ce70664d1001ab8d0796bac672ddd3912146b1ba18a2a0c03d94efeeb"
STACK = dict(torch="2.7.1+cu118", device="cuda", precision="fp32", deterministic=True, batch=32,
             requests_per_panel=768, forward_batches=192)
STAGES = ("setup", "direct", "global", "score")
CLOCKS = ("setup", "restore", *(f"{p}_{s}" for p in SPLITS for s in STAGES), "integrity")


def protocol(root):
    require(file_sha256(root.parents[1]/"SUBSTEPS-PREFER.md") == PLAN, "Changed PREFER plan")


def pins(reference):
    return dict(seed=reference["seed"], reference=digest(reference), stack=STACK.copy(), plan=PLAN)


def source(reference, name, offset):
    require(name in ARMS and offset in ASSISTED and reference["seed"] in SEEDS, "Unexpected state")
    arm = reference["arms"][name]
    require(assigned(reference["seed"], arm["wave"]) == name
            and tuple(r["offset"] for r in arm["snapshots"]) == ASSISTED, "Wrong reader")
    snapshot = arm["snapshots"][ASSISTED.index(offset)]
    row, = (r for r in arm["rows"] if r["offset"] == offset)
    require(row["model"] == snapshot["model"] and row["step"] == START+offset, "Unmatched observation")
    attrs = dict(seed=reference["seed"], wave=arm["wave"], arm=name, step=START+offset,
                 offset=offset, model=snapshot["model"], sha256=snapshot["sha256"], size=snapshot["size"])
    return attrs, row


def check(record, reference, name, offset):
    fixed, row = source(reference, name, offset)
    fields(record, (*fixed, "timing", "elapsed", "peak", "scores"))
    require(digest({k: record[k] for k in fixed}) == digest(fixed), "Changed identity")
    fields(record["timing"], CLOCKS)
    fields(record["scores"], SPLITS)
    times = record["timing"].values()
    require(all(map(valid_time, times)) and valid_time(record["elapsed"]) and sum(times) <= record["elapsed"]
            and type(record["peak"]) is int and record["peak"] > 0, "Wrong time or memory")
    for p in SPLITS:
        panel = record["scores"][p]
        require(verify_panel(panel, row["native"][p], row["assisted"][p]) == panel, "Changed panel")
    return record


def verify(report, reference):
    """Pass a verified REHEARSE report for the same seed."""
    fixed = pins(reference)
    fields(report, (*fixed, "arms"))
    require(digest({k: report[k] for k in fixed}) == digest(fixed), "Changed design")
    fields(report["arms"], ARMS)
    for name in ARMS:
        for t, record in zip(ASSISTED, report["arms"][name], strict=True):
            check(record, reference, name, t)
    return report


def join(parts, reference):
    records = {}
    for part in parts:
        fixed = pins(reference)
        fields(part, (*fixed, "record"))
        require(digest({k: part[k] for k in fixed}) == digest(fixed), "Crossed sources")
        r = part["record"]
        key = r["arm"], r["offset"]
        require(key not in records, "Duplicate reading")
        records[key] = r
    require(set(records) == {(a, t) for a in ARMS for t in ASSISTED}, "Missing comparison")
    arms = {a: [records[a, t] for t in ASSISTED] for a in ARMS}
    return verify(dict(**pins(reference), arms=arms), reference)


def read(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("seed", type=int, choices=SEEDS)
    cli.add_argument("files", nargs="+", type=Path)
    cli.add_argument("--root", type=Path, default=ROOT)
    cli.add_argument("--public", action="store_true")
    args = cli.parse_args()
    protocol(args.root)
    ref = original(read(args.root/f"rehearse-{args.seed}.json"), args.root)
    require(ref["seed"] == args.seed, "Wrong seed")
    if args.public:
        require(len(args.files) == 1, "Expected one report")
        verify(read(args.files[0]), ref)
        print("Verified PREFER", args.seed)
    else:
        print(json.dumps(join(map(read, args.files), ref), allow_nan=False, separators=(",", ":")))
