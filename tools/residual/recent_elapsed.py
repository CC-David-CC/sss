"""Reconcile completed dense runner intervals with a verified aggregate history."""

import csv
import sys

from .dense_elapsed import adapt
from .dense_speed import slopes
from .stage_pairs import require
from .wall_speed import elapsed, intervals


def report(rows, logs):
    history = {}
    for row in rows:
        seed = int(row["seed"])
        history.setdefault(seed, []).append(row)
    speeds = {(str(r["seed"]), r["end"]): r for r in slopes(rows)}
    fields = (
        "round", "tokens", "fresh", "seconds", "exact", "retained", "lost",
        "gained", "validation_loss", "train_loss",
    )
    require(logs, "No completed runner intervals")
    for name, end in sorted(logs, key=lambda k: (k[1], k[0])):
        require(name.isdigit() and (name, end) in speeds, "Unmatched interval")
        matching = [r for r in history[int(name)] if end - 64 < int(r["round"]) <= end]
        require(len(matching) == 64, "Incomplete round window")
        verified = [{k: float(r[k]) for k in fields} for r in matching]
        wall = elapsed(logs, name, [end], verified)
        speed = speeds[name, end]
        require(wall >= speed["seconds"], "Invalid elapsed time")
        yield {
            "seed": int(name), "end": end, "runner_seconds": wall,
            "training_seconds": speed["seconds"],
            "previous_fresh": speed["previous_fresh"], "fresh": speed["fresh"],
            "fresh_gain_per_runner_second": (speed["fresh"] - speed["previous_fresh"]) / wall,
        }


if __name__ == "__main__":
    with open(sys.argv[1], newline="") as f:
        rows = list(csv.DictReader(f))
    results = list(report(rows, intervals(adapt(sys.stdin))))
    writer = csv.DictWriter(sys.stdout, fieldnames=list(results[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(results)
