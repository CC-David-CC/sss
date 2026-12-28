"""Verify each interleaved continuation against its registered predecessor."""

import argparse
import json
from pathlib import Path

from sss.records import file_sha256
from sss.suites.ascii_school.reader_interleaved import BLOCK, anchored, plan
from .reader_substeps import aggregates, require
from .reader_substeps_compare import _verify_plan, read


def verify(run, prior):
    cfg = run["design"]
    seed, arch, start = cfg["seed"], cfg["arch"], cfg["start"]
    end = start+BLOCK
    require(cfg["schedule"] == "interleaved" and not any(k in cfg for k in ("presentation", "lag_parents"))
            and anchored(seed, arch, end, cfg["parent"], prior), "Wrong schedule or predecessor")
    order = plan(seed, end)
    steps = tuple(range(start+3072, end+1, 3072))
    result = _verify_plan(run, prior, order, steps)
    require(all({k: v["count"] for k, v in row["interval"].items()} == {"V": 768, "F": 768, "C": 1536}
                for row in result["rows"]), "Wrong task counts")
    return result


def reduce(source, receipt, earlier):
    run, prior = read(source), read(earlier)
    pin, size, seconds = receipt.read_text().split()
    run["archive"] = dict(sha256=pin, size=int(size), seconds=float(seconds))
    previous = {}
    aggregates(prior["rows"][-1]["scores"], previous)
    for row in run["rows"]:
        aggregates(row["scores"], previous)
    return verify(run, prior)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("report", type=Path)
    cli.add_argument("parent", type=Path)
    cli.add_argument("--source", type=Path)
    cli.add_argument("--receipt", type=Path)
    cli.add_argument("--earlier", type=Path)
    args = cli.parse_args()
    options = (args.source, args.receipt, args.earlier)
    if any(options) and not all(options):
        cli.error("Supply all three private inputs for reduction")
    prior = json.loads(args.parent.read_bytes())
    if args.source:
        run = reduce(*options)
        verify(run, prior)
        raw = json.dumps(run, allow_nan=False, separators=(",", ":"))
        require(not any(k in raw for k in ('"groups":', '"outputs":', '"hits":', '/home/', '/mnt/')),
                "Private material in report")
        with args.report.open("x") as f:
            print(raw, file=f)
    else:
        run = verify(json.loads(args.report.read_bytes()), prior)
    print(file_sha256(args.report), run["design"]["seed"], run["design"]["arch"], run["rows"][-1]["step"])


if __name__ == "__main__":
    main()
