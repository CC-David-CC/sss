"""Timing supplement for a verified q3_compare receipt, including restarts."""

import sys
from pathlib import Path
from statistics import mean

from .stage_pairs import DOC, SEEDS, read, require, write
from .wall_speed import elapsed, intervals


def report(receipt, logs):
    seed, end = receipt["seed"], receipt["end"]
    require(seed in SEEDS and end in (274, 288), "Expected paired screen or full stage")
    parent = read(DOC.parent / f"transfer-272/stage-{seed}-ladder-272.json")
    prev = parent["rounds"][-1]
    a, b = receipt["runs"]
    require((a["arm"], b["arm"]) == ("off", "fp32"), "Expected off and fp32")
    require(
        [r["inputs"] for r in a["rows"]] == [r["inputs"] for r in b["rows"]],
        "Changed inputs",
    )
    for run in [a, b]:
        arm = run["arm"]
        rows = run["rows"]
        require(
            [r["round"] for r in rows] == list(range(273, end + 1)), "Incomplete stage"
        )
        wall = elapsed(
            logs, f"{seed}-{arm}", [273, 274] + ([288] if end == 288 else []), rows
        )
        train = rows[-1]["seconds"] - prev["seconds"]
        require(0 < train <= wall, "Invalid timer")
        fresh = mean(r["fresh"] for r in rows)
        yield {
            "seed": seed,
            "end": end,
            "arm": arm,
            "diagnostic": end == 274,
            "training_seconds": train,
            "wall_seconds": wall,
            "fresh": fresh,
            "parent_fresh": parent["means"]["fresh"],
            "gain_per_wall_minute": 60 * (fresh - parent["means"]["fresh"]) / wall,
            "net_frozen": rows[-1]["exact"] - prev["exact"],
            "stable": run["stable"],
            "lost": sum(r["lost"] for r in rows),
            "gained": sum(r["gained"] for r in rows),
            "training_tokens_per_second": (rows[-1]["tokens"] - prev["tokens"]) / train,
            "peak_bytes": max(r["peak"] for r in rows),
        }


if __name__ == "__main__":
    source, dest, *paths = map(Path, sys.argv[1:])
    require(paths and not dest.exists(), "Supply logs and a new output")
    logs = {}
    for p in paths:
        with p.open() as f:
            part = intervals(f)
        require(not part.keys() & logs.keys(), "Duplicate timing")
        logs.update(part)
    write(dest, list(report(read(source), logs)))
