"""Count successful work once and include interruptions in serial elapsed time."""

import argparse
import json
from pathlib import Path
import re

from .reader_substeps import require
from .reader_substeps_field_summary import table
from .reader_substeps_lag_cost import durations
from .reader_substeps_longer import BASE, ENDS, SEEDS, STEP, cohort
from .reader_substeps_throughput import timestamp


def roster(end):
    require(type(end) is int and end in ENDS, "Unknown reporting horizon")
    return [(seed, step) for step in range(BASE+STEP, end+1, STEP) for seed in SEEDS]


def capture(text, seed, step, previous_stop):
    """Extract only differences. A retry follows the last accepted block, not a failed save."""
    marks = re.findall(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{9}Z$", text, re.M)
    lines = [line for line in text.splitlines() if line.startswith("Verified ")]
    require(len(marks) == 2 and len(lines) == 1 and (seed, step) in roster(ENDS[-1]),
            "Expected one completed block")
    match = re.fullmatch(rf"Verified longer-{seed}-{step}(?:-retry([1-9]))? ([a-f0-9]{{64}}) "
                         r"(\d+) (\d+(?:\.\d+)?) (\d+(?:\.\d+)?) (\d+(?:\.\d+)?) (\d+)", lines[0])
    require(match and text.index(marks[0]) < text.index(lines[0]) < text.index(marks[1]),
            "Wrong receipt or chronology")
    start, stop = map(timestamp, marks)
    require((previous_stop is None or start >= previous_stop) and 0 < stop-start <= 1800*10**9,
            "Overlapping or invalid execution clocks")
    clock = dict(seed=seed, step=step, sha256=match[2], size=int(match[3]), relay=float(match[4]),
                 wall_ns=stop-start, observed=[float(match[5]), float(match[6]), int(match[7])])
    return dict(clock=clock, retry=int(match[1] or 0),
                gap_ns=0 if previous_stop is None else start-previous_stop), stop


def collect(logs, end):
    records = []
    previous = None
    for text, pair in zip(logs, roster(end), strict=True):
        row, previous = capture(text, *pair, previous)
        records.append(row)
    return records


def audit(records, blocks, end):
    keys = roster(end)
    require(len(keys) == len(records) and len({r["clock"]["sha256"] for r in records}) == len(keys),
            "Missing or duplicate receipts")
    rows = []
    totals = {"familiar": [0, 0, 0], "omitted": [0, 0, 0]}
    elapsed_ns = 0
    for index, ((seed, step), row) in enumerate(zip(keys, records, strict=True)):
        clock = row["clock"]
        gap, retry = row["gap_ns"], row["retry"]
        require(set(row) == {"clock", "gap_ns", "retry"} and (clock["seed"], clock["step"]) == (seed, step)
                and type(gap) is int and gap >= 0 and (index or gap == 0)
                and type(retry) is int and 0 <= retry <= 9 and (not retry or gap > 0),
                "Unexpected job, gap or retry")
        block, = [b for b in blocks[seed] if b["rows"][-1]["step"] == step]
        times = durations(clock, block)
        elapsed_ns += clock["wall_ns"] + gap
        rows.append((seed, step, retry, f"{gap/1e9:.3f}", *(f"{t:.3f}" for t in times)))
        for family, counts in totals.items():
            cell = block["rows"][-1]["scores"]["fresh"]["native"]["cells"][family]
            for i, k in enumerate(("retained", "gained", "lost")):
                n = cell["change"][k]
                require(type(n) is int and 0 <= n <= (1728 if family == "familiar" else 576),
                        "Invalid strict transition")
                counts[i] += n
    elapsed = elapsed_ns/1e9
    successful = len(keys)*8*STEP
    rates = [(name, *counts, *(f"{n/elapsed:.6f}" for n in counts)) for name, counts in totals.items()]
    return (table("Seed|Step|Retry|Prior gap|Train|Probe|Setup|Restore|Boundary|Split|Save|Relay|Run|Wall", rows)
            + f"\n\n{successful:,} verified training requests in {elapsed:,.3f} elapsed seconds"
              f" ({successful/elapsed:.3f} requests/s).\n\n"
            + table("Fresh family|Kept|New|Lost|Kept/s|New/s|Lost/s", rates))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("end", type=int, choices=ENDS)
    parser.add_argument("clocks", type=Path)
    parser.add_argument("--logs", type=Path, help="Directory of private successful launch logs")
    args = parser.parse_args()
    if args.logs:
        logs = ((args.logs/f"longer-{seed}-{step}.log").read_text() for seed, step in roster(args.end))
        records = collect(logs, args.end)
    else:
        records = json.loads(args.clocks.read_bytes())
    result = audit(records, cohort(args.end), args.end)
    if args.logs:
        with args.clocks.open("x") as f:
            print(json.dumps(records, separators=(",", ":"), allow_nan=False), file=f)
    print(result)


if __name__ == "__main__":
    main()
