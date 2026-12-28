"""Account for each new row-order continuation and the serial time between them."""

import argparse
import json
from pathlib import Path
import re

from sss.suites.ascii_school.reader_substeps_row_order import ARMS, BATCH, STEP
from .reader_substeps import require
from .reader_substeps_lag_cost import durations
from .reader_substeps_lag_loss import csv_bytes
from .reader_substeps_row_check import schedule
from .reader_substeps_row_report import MILESTONES, REPORTS, ROOT, blocks
from .reader_substeps_throughput import timestamp


def jobs(end):
    require(type(end) is int and end in REPORTS, "Wrong horizon")
    return [job for job in schedule(recovery=end not in MILESTONES) if job[-1] <= end]


def collect(texts, end, first_attempt=None):
    previous = timestamp(first_attempt) if first_attempt else None
    records = []
    for (seed, arm, step), text in zip(jobs(end), texts, strict=True):
        stamps = re.findall(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{9}Z$", text, re.M)
        lines = re.findall(r"^Verified .*$", text, re.M)
        require(len(stamps) == 2 and len(lines) == 1 and
                text.index(stamps[0]) < text.index(lines[0]) < text.index(stamps[1]), "Incomplete log")
        receipt = re.fullmatch(rf"Verified rows-{seed}-{arm}-{step}(?:-retry([1-9]))? ([a-f0-9]{{64}}) "
                               r"(\d+) (\d+(?:\.\d+)?) (\d+(?:\.\d+)?) (\d+(?:\.\d+)?) (\d+)", lines[0])
        start, stop = map(timestamp, stamps)
        require(receipt and (previous is None or start >= previous) and
                0 < stop-start <= 1800*10**9, "Unmatched job or overlapping clocks")
        clock = dict(seed=seed, step=step, sha256=receipt[2], size=int(receipt[3]),
                     relay=float(receipt[4]), wall_ns=stop-start,
                     observed=[float(receipt[5]), float(receipt[6]), int(receipt[7])])
        records.append(dict(arm=arm, clock=clock, retry=int(receipt[1] or 0),
                            gap_ns=start-previous if previous is not None else 0))
        previous = stop
    return records


def audit(records, grid, end):
    keys = jobs(end)
    require(len(keys) == len(records) == len({r["clock"]["sha256"] for r in records}),
            "Incomplete or repeated receipts")
    measured = []
    for index, (key, row) in enumerate(zip(keys, records, strict=True)):
        seed, arm, step = key
        gap, retry, clock = (row[k] for k in ("gap_ns", "retry", "clock"))
        require(set(row) == {"arm", "gap_ns", "retry", "clock"} and
                (clock["seed"], row["arm"], clock["step"]) == key and
                type(gap) is int and gap >= 0 and type(retry) is int and 0 <= retry <= 9
                and (index > 0 or bool(gap) == bool(retry)) and (not retry or gap > 0),
                "Wrong execution order or missing time")
        block = grid[key]
        require(block["design"]["presentation"]["arm"] == arm, "Different presentation")
        names = ("train", "probe", "setup", "restore", "boundary", "split", "save", "relay", "run", "wall")
        times = dict(zip(names, durations(clock, block), strict=True))
        measured.append(dict(seed=seed, arm=arm, step=step, retry=retry, prior_gap=gap/1e9, **times))
    return measured


def rates(measured, grid):
    """Include all gaps in the overall rate. Avoid attributing queue time to one arm."""
    result = []
    for label in (*ARMS[1:], "all"):
        subset = [r for r in measured if r["arm"] == label or label == "all"]
        elapsed = sum(r["wall"] for r in subset)
        if label == "all":
            elapsed += sum(r["prior_gap"] for r in subset)
        for family in ("familiar", "omitted"):
            last = [grid[r["seed"], r["arm"], r["step"]]["rows"][-1] for r in subset]
            cells = [r["scores"]["fresh"]["native"]["cells"][family] for r in last]
            totals = {k: sum(c["change"][k] for c in cells) for k in ("retained", "lost", "gained")}
            examples = STEP*BATCH*len(cells)
            result.append(dict(arm=label, orders=family, requests=examples, elapsed=elapsed,
                               requests_per_s=examples/elapsed, **totals,
                               **{k+"_per_s": n/elapsed for k, n in totals.items()}))
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("end", choices=REPORTS, type=int)
    cli.add_argument("--logs", type=Path)
    cli.add_argument("--first-attempt", help="Original nanosecond UTC start if the first block retried")
    cli.add_argument("--out", type=Path)
    args = cli.parse_args()
    if args.first_attempt and not args.logs:
        cli.error("--first-attempt requires --logs")
    dest = args.out or ROOT/f"rows-{args.end}"
    path = dest/"clocks.json"
    if args.logs:
        records = collect(((args.logs/f"rows-{s}-{a}-{t}.log").read_text()
                           for s, a, t in jobs(args.end)), args.end, args.first_attempt)
    else:
        records = json.loads(path.read_bytes())
    grid = blocks(args.end)
    measured = audit(records, grid, args.end)
    data = {"clocks.json": (json.dumps(records, sort_keys=True, allow_nan=False)+"\n").encode(),
            "timing.csv": csv_bytes(measured), "rates.csv": csv_bytes(rates(measured, grid))}
    for name, payload in data.items():
        if args.logs:
            with (dest/name).open("xb") as f:
                f.write(payload)
        require((dest/name).read_bytes() == payload, "Changed "+name)
    print("Checked", len(records), "row-order intervals")


if __name__ == "__main__":
    main()
