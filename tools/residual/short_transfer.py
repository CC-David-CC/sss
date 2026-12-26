"""Reconcile sealed two-round continuations. Timing includes process startup."""

import csv
import sys
from pathlib import Path
from statistics import mean

from sss.suites.ascii_school.residual_report import read, require


def timing(log):
    times = {}
    start = None
    for line in log.read_text().splitlines():
        if line.startswith(("START ", "DONE ")):
            tag, key, t = line.split()
            if tag == "START":
                require(
                    start is None and key not in times,
                    "Duplicate or overlapping attempt",
                )
                start = key, int(t)
            else:
                require(
                    start and start[0] == key and int(t) > start[1], "Invalid duration"
                )
                times[key] = int(t) - start[1]
                start = None
    require(start is None, "Incomplete attempt")
    return times


def collect(root, folder, rate):
    from .path_receipt import SEEDS, audit, load_checkpoint, root_proof, verify_pairs

    require(rate in ("quarter", "sixteenth"), "Unknown rate")
    times = timing(folder / "timing.log")
    labels = [f"{arm}-{rate}-q4" for arm in ("stay", "jump")]
    results = []
    for seed in SEEDS:
        p = root / f"q1-sum4-{seed}-256-v1"
        proof = root_proof(p, seed)
        parent = load_checkpoint(p / "slot0.pt")
        baseline = mean(
            read(p / f"r{i:06d}/assessment.json")["row"]["fresh"]
            for i in range(241, 257)
        )
        rows = []
        for label in labels:
            key = f"{seed}-{label.split('-')[0]}"
            row = audit(folder / key, seed, label, proof, parent)
            rows.append(row)
            end = row["rounds"][-1]
            seconds = times.pop(key)
            results.append(
                {
                    "seed": seed,
                    "treatment": label,
                    "rate": row["config"]["rate"],
                    "parent_fresh": baseline,
                    "converted": row["converted"]["exact"],
                    "first": row["first"]["exact"],
                    "frozen": end["exact"],
                    "fresh": end["fresh"],
                    "lost": end["reference"]["lost"],
                    "seconds": seconds,
                    "gain_per_second": (end["fresh"] - baseline) / seconds,
                    "matching": row["matching"],
                    "parent": row["config"]["parent"],
                    "implementation": row["config"]["implementation"],
                    "archive": row["archive"],
                }
            )
        verify_pairs(rows, labels)
    require(not times, "Extra attempt")
    return results


if __name__ == "__main__":
    import torch

    root, folder, rate, output = sys.argv[1:]
    torch.set_num_threads(1)
    results = collect(Path(root), Path(folder), rate)
    with Path(output).open("x", newline="") as f:
        writer = csv.DictWriter(f, list(results[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
