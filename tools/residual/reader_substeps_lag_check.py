"""Verify one post-persistence block using the exact incoming report and receipt."""

import argparse
import json
from pathlib import Path

from sss.records import file_sha256
from sss.suites.ascii_school.reader_substeps_lag import STEP, lineage, plan
from .reader_substeps import aggregates, require
from .reader_substeps_compare import _verify_plan, read


def verify(run, prior):
    cfg = run["design"]
    seed, start = cfg["seed"], cfg["start"]
    end = start+STEP
    chain = lineage(seed, end, prior, prior["sha256"])
    require(cfg.get("lag_parents") == chain and run["sha256"] not in chain,
            "Broken lag history")
    steps = tuple(range(start+3072, end+1, 3072))
    checked = _verify_plan(run, prior, plan(seed, end), steps)
    body = json.dumps(checked, allow_nan=False, separators=(",", ":"))
    require(not any(s in body for s in ('"groups":', '"outputs":', '"hits":', '/mnt/', '/home/')),
            "Unexpected private fields")
    return checked


def reduce(folder, receipt, earlier):
    run, prior = read(folder), read(earlier)
    pin, size, seconds = receipt.read_text().split()
    run["archive"] = dict(sha256=pin, size=int(size), seconds=float(seconds))
    masks = {}
    aggregates(prior["rows"][-1]["scores"], masks)
    for row in run["rows"]:
        aggregates(row["scores"], masks)
    return verify(run, prior)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("report", type=Path)
    p.add_argument("parent", type=Path)
    p.add_argument("--source", type=Path)
    p.add_argument("--earlier", type=Path)
    p.add_argument("--receipt", type=Path)
    args = p.parse_args()
    if len({bool(args.source), bool(args.earlier), bool(args.receipt)}) != 1:
        p.error("Supply the source, earlier directory and receipt together")
    parent = json.loads(args.parent.read_bytes())
    if args.source:
        result = reduce(args.source, args.receipt, args.earlier)
        verify(result, parent)
        with args.report.open("x") as out:
            print(json.dumps(result, separators=(",", ":"), allow_nan=False), file=out)
    else:
        result = verify(json.loads(args.report.read_bytes()), parent)
    print(file_sha256(args.report), result["design"]["seed"], result["rows"][-1]["step"])
