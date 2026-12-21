"""Reconcile whole invocation intervals to all verified per-round metrics."""

import json
import sys
from datetime import datetime
from pathlib import Path

from .from_parent import cumulative
from .stage_pairs import read, require, write


def clock(stamp):
    return datetime.strptime(stamp, "%a %b %d %I:%M:%S %p UTC %Y")


def intervals(lines):
    active = None
    done = {}
    for line in lines:
        if line.startswith(("START ", "DONE ")):
            event, name, n, stamp = line.strip().split(maxsplit=3)
            key = (name, int(n))
            if event == "START":
                require(active is None and key not in done, "Ambiguous start")
                active = key
                start = clock(stamp)
                metrics = []
            else:
                require(active == key, "Wrong end")
                seconds = (clock(stamp) - start).total_seconds()
                require(
                    seconds > 0 and metrics and metrics[-1]["round"] == key[1],
                    "Invalid interval",
                )
                done[key] = (seconds, metrics)
                active = None
        elif line.startswith("METRIC "):
            require(active is not None, "Unattributed metric")
            metrics.append(json.loads(line[7:]))
    return done


def elapsed(logs, name, ends, verified):
    rows = []
    wall = 0
    for n in ends:
        seconds, metrics = logs[name, n]
        wall += seconds
        rows.extend(metrics)
    fields = (
        "round",
        "tokens",
        "fresh",
        "seconds",
        "exact",
        "retained",
        "lost",
        "gained",
        "validation_loss",
        "train_loss",
    )
    require(
        len(rows) == len(verified)
        and all(
            all(r[k] == q[k] for k in fields)
            for r, q in zip(rows, verified, strict=True)
        ),
        "Log mismatch",
    )
    return wall


def report(logs, stages):
    index = {(s["seed"], s["arm"], s["end"]): s for stage in stages for s in stage}
    for row in cumulative(stages):
        wall = rate = extra = None
        if not row["missing"]:
            ends = list(range(272, row["end"] + 1, 16))
            verified = [
                r for n in ends for r in index[row["seed"], row["arm"], n]["rounds"]
            ]
            wall = elapsed(
                logs, f"{row['seed']}-{row['arm']}-quarter-q4", [258, *ends], verified
            )
            extra = wall - row["seconds"]
            require(extra >= 0, "Clock mismatch")
            rate = (row["fresh"] - row["parent_fresh"]) / wall
        yield dict(
            **row,
            wall_seconds=wall,
            outside_training_seconds=extra,
            per_wall_second=rate,
        )


if __name__ == "__main__":
    dest, folder, *dirs = map(Path, sys.argv[1:])
    require(not dest.exists(), "Use fresh destination")
    logs = {}
    for n in range(5, 6 + len(dirs)):
        with (folder / f"sss-heads-path{n}.log").open() as f:
            chunk = intervals(f)
        require(not logs.keys() & chunk.keys(), "Duplicate invocation")
        logs.update(chunk)
    stages = [
        [read(p) for p in d.glob(f"stage-*-{272 + i * 16}.json")]
        for i, d in enumerate(dirs)
    ]
    write(dest, list(report(logs, stages)))
