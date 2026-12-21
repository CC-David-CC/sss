"""Match dense runner events to verified rounds. Read concatenated finished logs from stdin."""

import csv
import json
import sys
from datetime import datetime

from .dense_speed import slopes
from .wall_speed import elapsed, intervals


def adapt(lines):
    active = None
    start = None
    for line in lines:
        if line.startswith("VERIFIED "):
            if active is not None:
                raise ValueError("Overlapping dense runs")
            _, seed, prior = line.split()
            active = (int(seed), int(prior) + 64)
        elif (
            line.startswith("{") and (event := json.loads(line)).get("event") == "fresh"
        ):
            if start or active is None or active[0] != event["spec"]["seed"]:
                raise ValueError("Unexpected runner startup")
            start = datetime.strptime(event["at"], "%Y-%m-%dT%H:%M:%SZ")
            yield f"START {active[0]} {active[1]} " + start.strftime(
                "%a %b %d %I:%M:%S %p UTC %Y"
            )
        elif line.startswith("METRIC "):
            yield line
        elif line.startswith("DONE "):
            if not start:
                raise ValueError("Missing startup")
            yield line
            active = start = None
    if active:
        raise ValueError("Incomplete run")


def measurements(rows, lines):
    logs = intervals(adapt(lines))
    data = {}
    for r in rows:
        data.setdefault(int(r["seed"]), []).append(
            {
                k: float(r[k])
                for k in (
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
            }
        )
    for point in slopes(rows):
        seed, end = point["seed"], point["end"]
        if end <= 512:
            continue
        seconds = elapsed(logs, str(seed), [end], data[seed][end - 64 : end])
        if seconds < point["seconds"]:
            raise ValueError("Invalid timer")
        yield dict(
            **point,
            runner_seconds=seconds,
            other_seconds=seconds - point["seconds"],
            fresh_gain_per_runner_second=(point["fresh"] - point["previous_fresh"])
            / seconds,
        )


if __name__ == "__main__":
    with open(sys.argv[1], newline="") as f:
        results = list(measurements(list(csv.DictReader(f)), sys.stdin))
    writer = csv.DictWriter(
        sys.stdout, fieldnames=list(results[0]), lineterminator="\n"
    )
    writer.writeheader()
    writer.writerows(results)
