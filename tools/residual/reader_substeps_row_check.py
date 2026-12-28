"""Verify one branch of the practice row-order comparison, including its parent."""

import argparse
import json
from pathlib import Path

from sss.records import file_sha256
from sss.suites.ascii_school.reader_substeps_row_order import ARMS, ENDS, STEP
from sss.suites.ascii_school.reader_substeps_row_recovery import BLOCKS, RECOVERY, manifest, require_anchor
from .reader_substeps import require
from .reader_substeps_longer_check import reduce as reduce_block, verify as verify_block


def schedule(*, recovery=False):
    """Keep both presentations adjacent and alternate which runs first."""
    ends = RECOVERY.ends if recovery else ENDS
    for i, end in enumerate(ends, start=BLOCKS.index(ends[0])):
        for seed in (7612, 7613, 7614):
            order = ARMS[1:] if (seed+i) % 2 == 0 else ARMS[:0:-1]
            for arm in order:
                yield seed, arm, end


def check_presentation(cfg, prior, arm):
    seed, end = cfg["seed"], cfg["start"] + STEP
    require(arm in ARMS[1:] and end in BLOCKS, "Unknown changed presentation")
    expected = manifest(seed, arm, end)
    require(cfg.get("presentation") == expected and cfg["composition"] == expected["practice"]
            and cfg["tokens"] == expected["positions"], "Wrong practice layout")
    before = prior.get("presentation")
    if end == ENDS[0]:
        require("presentation" not in prior, "Expected an unmodified fork")
    else:
        require(before == manifest(seed, arm, end-STEP), "Wrong branch or predecessor")
    require(expected["distinct"] == 1 if arm == "fixed" else expected["distinct"] > 1,
            "Wrong number of row layouts")


def verify(run, prior, arm):
    check_presentation(run["design"], prior["design"], arm)
    cfg = run["design"]
    if cfg["start"] >= RECOVERY.begin:
        require_anchor(cfg["seed"], arm, cfg["start"]+STEP, prior)
    return verify_block(run, prior)


def reduce(folder, receipt, earlier, arm):
    """Strip group masks only after counting overlaps with the exact preceding step."""
    result = reduce_block(folder, receipt, earlier)
    prior = json.loads((earlier/"run.json").read_bytes())
    check_presentation(result["design"], prior["design"], arm)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arm", choices=ARMS[1:])
    parser.add_argument("report", type=Path)
    parser.add_argument("parent", type=Path)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--earlier", type=Path)
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args()
    if len({bool(args.source), bool(args.earlier), bool(args.receipt)}) != 1:
        parser.error("Supply source, earlier directory and archive receipt together")
    prior = json.loads(args.parent.read_bytes())
    if args.source:
        result = reduce(args.source, args.receipt, args.earlier, args.arm)
        verify(result, prior, args.arm)
        with args.report.open("x") as f:
            print(json.dumps(result, separators=(",", ":"), allow_nan=False), file=f)
    else:
        result = verify(json.loads(args.report.read_bytes()), prior, args.arm)
    print(file_sha256(args.report), result["design"]["seed"], args.arm, result["rows"][-1]["step"])


if __name__ == "__main__":
    main()
