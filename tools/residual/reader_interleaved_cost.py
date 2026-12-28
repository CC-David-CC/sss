"""Bind serial training clocks to the two waves of interleaved continuations."""

import argparse
import json
from math import isfinite
from pathlib import Path
import re

from sss.suites.ascii_school.reader_interleaved import BLOCK, ENDS, schedule
from .reader_interleaved import verify
from .reader_substeps import require
from .reader_substeps_lag_loss import csv_bytes
from .reader_substeps_throughput import timestamp

ROOT = Path("docs/residual/reader-transfer/paired/substeps")
STAMP = r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{9}Z"


def jobs(end):
    require(end in ENDS, "Unknown wave")
    return [key for key in schedule() if key[0] <= end]


def stem(step, seed, arch):
    return f"compare-{seed}-{arch}-interleaved-{step}"


def collect(texts, end, first_attempt=None):
    """Export relative intervals only, including gaps and any failed launches."""
    previous = None
    if first_attempt:
        require(re.fullmatch(STAMP, first_attempt), "Missing initial clock")
        previous = timestamp(first_attempt)
    result = []
    for key, text in zip(jobs(end), texts, strict=True):
        stamps = re.findall("^"+STAMP+"$", text, re.M)
        lines = re.findall(r"^Verified .*$", text, re.M)
        require(len(stamps) == 2 and len(lines) == 1 and
                text.index(stamps[0]) < text.index(lines[0]) < text.index(stamps[1]), "Incomplete clock")
        receipt = re.fullmatch(rf"Verified {stem(*key)}(?:-retry([1-9]))? ([a-f0-9]{{64}}) "
                               r"(\d+) (\d+(?:\.\d+)?) (\d+(?:\.\d+)?) (\d+(?:\.\d+)?) (\d+)", lines[0])
        start, stop = map(timestamp, stamps)
        require(receipt and (previous is None or previous <= start) and 0 < stop-start <= 1800*10**9,
                "Wrong launch or overlapping interval")
        step, seed, arch = key
        result.append(dict(step=step, seed=seed, arch=arch, retry=int(receipt[1] or 0),
                           wall_ns=stop-start, gap_ns=0 if previous is None else start-previous,
                           sha256=receipt[2], size=int(receipt[3]), relay=float(receipt[4]),
                           run=float(receipt[5]), train=float(receipt[6]), peak=int(receipt[7])))
        previous = stop
    return result


def measure(clocks, grid, end):
    fields = set("step seed arch retry wall_ns gap_ns sha256 size relay run train peak".split())
    keys = jobs(end)
    require(len(keys) == len(clocks) == len({c["sha256"] for c in clocks}) and set(keys) == set(grid),
            "Missing or repeated blocks")
    elapsed_ns = 0
    rows = []
    for i, (key, receipt) in enumerate(zip(keys, clocks, strict=True)):
        require(set(receipt) == fields and tuple(receipt[k] for k in ("step", "seed", "arch")) == key,
                "Changed reader or order")
        step, seed, arch = key
        run = grid[key]
        cfg, last = run["design"], run["rows"][-1]
        gap, wall, retry = (receipt[k] for k in ("gap_ns", "wall_ns", "retry"))
        require(all(type(n) is int for n in (gap, wall, retry))
                and 0 <= retry <= 9 and 0 < wall <= 1800*10**9 and gap >= 0
                and (i or bool(gap) == bool(retry)) and (not retry or gap), "Invalid retry or clock")
        require((last["step"], cfg["seed"], cfg["arch"]) == key and cfg["schedule"] == "interleaved"
                and cfg["tokens"] == BLOCK*800 and receipt["sha256"] == run["sha256"]
                and run["archive"] == dict(sha256=receipt["sha256"], size=receipt["size"],
                                           seconds=receipt["relay"])
                and (run["elapsed"], last["train_s"], run["peak"]) ==
                (receipt["run"], receipt["train"], receipt["peak"]), "Different run or archive")
        parts = {k: run[k+"_s"] for k in ("setup", "restore", "boundary", "split", "save")}
        parts.update(train=last["train_s"], probe=sum(r["probe_s"] for r in run["rows"]))
        seconds = wall/1e9
        require(all(isfinite(t) and t > 0 for t in parts.values()) and
                sum(parts.values()) <= run["elapsed"] <= seconds and 0 < receipt["relay"] <= seconds,
                "Inconsistent durations")
        elapsed_ns += wall+gap
        examples = BLOCK*8
        rows.append(dict(step=step, seed=seed, arch=arch, retry=retry, prior_gap=gap/1e9,
                         **parts, relay=receipt["relay"], run=run["elapsed"], wall=seconds,
                         examples=examples, examples_per_wall_s=examples/seconds,
                         cumulative_s=elapsed_ns/1e9, cumulative_examples_per_s=examples*(i+1)/(elapsed_ns/1e9)))
    return rows


def histories(end):
    result = {}
    for step, seed, arch in jobs(end):
        def read(t):
            return json.loads((ROOT/(stem(t, seed, arch)+".json")).read_bytes())
        prior = result[step-BLOCK, seed, arch] if step > ENDS[0] else read(step-BLOCK)
        run = verify(read(step), prior)
        result[step, seed, arch] = run
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("end", type=int, choices=ENDS)
    cli.add_argument("folder", type=Path)
    cli.add_argument("--logs", type=Path)
    cli.add_argument("--first-attempt", help="Original UTC dispatch with nine fractional digits if first block retried")
    args = cli.parse_args()
    if args.first_attempt and not args.logs:
        cli.error("--first-attempt needs logs")
    path = args.folder/"clocks.json"
    if args.logs:
        logs = ((args.logs/(stem(*k)+".log")).read_text() for k in jobs(args.end))
        clocks = collect(logs, args.end, args.first_attempt)
    else:
        clocks = json.loads(path.read_bytes())
    rows = measure(clocks, histories(args.end), args.end)
    for file, data in ((path, (json.dumps(clocks, sort_keys=True, allow_nan=False)+"\n").encode()),
                       (args.folder/"timing.csv", csv_bytes(rows))):
        if args.logs:
            with file.open("xb") as f:
                f.write(data)
        require(file.read_bytes() == data, "Changed "+file.name)
    print("Verified", len(rows), "blocks over", rows[-1]["cumulative_s"], "seconds")


if __name__ == "__main__":
    main()
