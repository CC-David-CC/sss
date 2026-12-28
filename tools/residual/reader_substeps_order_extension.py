"""Bind a later practice-order block to the 49,152 checkpoint of its own rotation."""

import argparse
import json
from pathlib import Path

from sss.records import file_sha256
from sss.suites.ascii_school.reader_substeps_order_pins import CHECKPOINTS
from sss.suites.ascii_school.reader_substeps_order_retention import BASE, STEP, parent, plan
from .reader_substeps import require
from .reader_substeps_phase import _check_schedule, _read_block, _verify, pin


def verify(run, prior, ref):
    cfg = run["design"]
    block = tuple(cfg["block"])
    expected = parent(*block)
    order = plan(*block)
    steps = list(range(block[-1]-STEP+3072, block[-1]+1, 3072))
    _check_schedule(cfg, prior, ref, expected, order, steps)
    first = prior["sha256"] if expected[-1] == BASE else prior["design"]["parent"]
    require(pin(first) and first == CHECKPOINTS.get(block[:3])
            and len({first, prior["sha256"], run["sha256"]}) == (2 if expected[-1] == BASE else 3),
            "Different or repeated order checkpoint")
    return _verify(run, prior, order)


def reduce(source, archive, earlier, ref):
    run, prior = _read_block(source, archive, earlier)
    return verify(run, prior, ref)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for arg in ("report", "reference", "parent"):
        cli.add_argument(arg, type=Path)
    cli.add_argument("--source", type=Path)
    cli.add_argument("--archive", type=Path)
    args = cli.parse_args()
    ref = json.loads(args.reference.read_bytes())
    if bool(args.source) != bool(args.archive):
        cli.error("Supply source and archive together")
    if args.source:
        result = reduce(args.source, args.archive, args.parent, ref)
        with args.report.open("x") as f:
            print(json.dumps(result, separators=(",", ":"), allow_nan=False), file=f)
    else:
        prior = json.loads(args.parent.read_bytes())
        result = verify(json.loads(args.report.read_bytes()), prior, ref)
    print(file_sha256(args.report), result["design"]["block"])
