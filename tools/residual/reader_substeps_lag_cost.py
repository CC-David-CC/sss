"""Measure strict gains, losses and retention per training and verified wall second."""

import argparse
import json
import math
from pathlib import Path
import re

from sss.suites.ascii_school.reader_substeps_lag import AT_BASE, BLOCKS
from .reader_substeps import require
from .reader_substeps_extension_cost import wall
from .reader_substeps_field_summary import table
from .reader_substeps_lag import MILESTONES
from .reader_substeps_lag_groups import histories
from .reader_substeps_throughput import timestamp


def jobs(end):
    require(end in MILESTONES, "Unknown milestone")
    return [(seed, step) for step in BLOCKS if step <= end for seed in AT_BASE]


def capture(text, seed, step):
    """Read a successful interval. Failed attempts need separate costs."""
    clocks = re.findall(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{9}Z$", text, re.M)
    lines = [line for line in text.splitlines() if line.startswith("Verified ")]
    require(len(lines) == 1 and len(clocks) == 2 and (seed, step) in jobs(MILESTONES[-1]),
            "Incomplete launch")
    match = re.fullmatch(rf"Verified lag-{seed}-{step}(?:-retry[1-9])? ([a-f0-9]{{64}}) "
                         r"(\d+) (\d+(?:\.\d+)?) (\d+(?:\.\d+)?) (\d+(?:\.\d+)?) (\d+)", lines[0])
    require(match and text.index(clocks[0]) < text.index(lines[0]) < text.index(clocks[1]),
            "Different archive or launch order")
    start, stop = map(timestamp, clocks)
    require(0 < stop-start <= 1800*10**9, "Out of range clock")
    return dict(seed=seed, step=step, sha256=match[1], size=int(match[2]), relay=float(match[3]),
                wall_ns=stop-start, observed=[float(match[4]), float(match[5]), int(match[6])])


def durations(clock, run):
    seconds = wall({k: v for k, v in clock.items() if k != "observed"}, run)
    train = run["rows"][-1]["train_s"]
    require(clock.get("observed") == [run["elapsed"], train, run["peak"]], "Readback mismatch")
    probe = sum(row["probe_s"] for row in run["rows"])
    parts = [run[k] for k in ("setup_s", "restore_s", "boundary_s", "split_s", "save_s")]
    require(all(math.isfinite(t) and t > 0 for t in [train, probe, *parts]) and
            train+probe+sum(parts) <= run["elapsed"] <= seconds, "Impossible interval")
    return train, probe, *parts, clock["relay"], run["elapsed"], seconds


def report(clocks, end):
    keys = jobs(end)
    require([(c["seed"], c["step"]) for c in clocks] == keys
            and len({c["sha256"] for c in clocks}) == len(keys), "Incomplete or repeated cohort")
    runs = histories(end)
    times, scores = [], []
    for (seed, step), clock in zip(keys, clocks, strict=True):
        block = next(b for b in runs[seed] if b["rows"][-1]["step"] == step)
        elapsed = durations(clock, block)
        times.append((seed, step, *(f"{v:.3f}" for v in elapsed)))
        cells = block["rows"][-1]["scores"]["fresh"]["native"]["cells"]
        for family in ("familiar", "omitted"):
            change = cells[family]["change"]
            counts = [change[k] for k in ("retained", "gained", "lost")]
            rates = [f"{n/t:.5f}" for t in (elapsed[0], elapsed[-1]) for n in counts]
            scores.append((seed, step, family, *counts, *rates))
    return (table("Seed|Step|Train|Probe|Setup|Restore|Boundary|Split|Save|Relay|Run|Wall", times)
            + "\n\n" + table("Seed|Step|Family|Kept|New|Lost|Kept/train s|New/train s|Lost/train s|"
                              "Kept/wall s|New/wall s|Lost/wall s", scores))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("end", type=int, choices=MILESTONES)
    p.add_argument("clocks", type=Path)
    p.add_argument("--logs", nargs="+", type=Path)
    args = p.parse_args()
    if args.logs:
        records = [capture(path.read_text(), *k) for path, k in zip(args.logs, jobs(args.end), strict=True)]
    else:
        records = json.loads(args.clocks.read_bytes())
    print(report(records, args.end))
    if args.logs:
        with args.clocks.open("x") as f:
            print(json.dumps(records, separators=(",", ":"), allow_nan=False), file=f)
