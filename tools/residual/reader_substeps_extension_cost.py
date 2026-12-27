"""Additional useful groups per verified wall second after the staged benchmark."""

import argparse
import json
from pathlib import Path
import re

from .reader_substeps import require
from .reader_substeps_field_summary import table
from .reader_substeps_recovery import LABELS, SEEDS, STEPS, audit
from .reader_substeps_throughput import timestamp
from .reader_substeps_trajectories import ROOT, extended_cohort

CLOCKS = ROOT/"extension-wall.json"
HISTORY = ROOT/"recovery-73728.json"
ORDER = tuple((s, step) for step in STEPS[1:] for s in SEEDS)


def capture(text, seed, step):
    """Accept a serial launch with exactly one successful, identified readback."""
    marks = re.findall(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{9}Z$", text, re.M)
    lines = [line for line in text.splitlines() if line.startswith("verified ")]
    require(len(marks) == 2 and len(lines) == 1 and (seed, step) in ORDER, "Wrong launch")
    m = re.fullmatch(rf"verified {seed}-packet-staged-{step} \['([a-f0-9]{{64}})', '(\d+)', "
                     r"'([0-9.]+)'\] [0-9.]+ [0-9.]+ \d+", lines[0])
    require(m and text.index(marks[0]) < text.index(lines[0]) < text.index(marks[1]), "Wrong readback")
    start, end = map(timestamp, marks)
    require(0 < end-start <= 1800*10**9, "Invalid elapsed time")
    return dict(seed=seed, step=step, sha256=m[1], size=int(m[2]), relay=float(m[3]), wall_ns=end-start)


def wall(entry, block):
    cfg = block["design"]
    require(set(entry) == {"seed", "step", "sha256", "size", "relay", "wall_ns"}
            and type(entry["wall_ns"]) is int and 0 < entry["wall_ns"] <= 1800*10**9,
            "Invalid clock")
    seconds = entry["wall_ns"]/10**9
    require((entry["seed"], entry["step"]) == (cfg["seed"], block["rows"][-1]["step"])
            and (cfg["arch"], cfg["schedule"]) == ("packet", "staged")
            and cfg["tokens"] == 9830400 and entry["sha256"] == block["sha256"]
            and block["archive"] == dict(sha256=entry["sha256"], size=entry["size"], seconds=entry["relay"])
            and 0 < entry["relay"] <= seconds and 0 < block["elapsed"] <= seconds, "Mismatched archive")
    return seconds


def report(entries, records):
    require(tuple((r["seed"], r["step"]) for r in entries) == ORDER, "Incomplete serial jobs")
    audit(records)
    runs, _ = extended_cohort(STEPS[-1])
    receipts = {(r["seed"], r["step"]): r for r in entries}
    rows = []
    for rec in records:
        seed = rec["seed"]
        a, b = (wall(receipts[seed, step], block)
                for step, block in zip(STEPS[1:], runs[seed][-2:], strict=True))
        for family in ("familiar", "omitted"):
            bins = rec["counts"]["fresh"][family]
            new, lost = (bins[LABELS.index(code)] for code in ("011", "100"))
            rows.append((seed, family, f"{a:.3f}", f"{b:.3f}", f"{a+b:.3f}",
                         new, lost, f"{new/(a+b):.5f}", f"{(new-lost)/(a+b):.5f}"))
    return table("Seed|Family|First s|Second s|Total s|011|100|New/s|Balance/s", rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--logs", type=Path, nargs=6, help="Private logs in step then seed order")
    args = p.parse_args()
    values = ([capture(path.read_text(), *key) for path, key in zip(args.logs, ORDER, strict=True)]
              if args.logs else json.loads(CLOCKS.read_bytes()))
    print(report(values, json.loads(HISTORY.read_bytes())))
    if args.logs:
        with CLOCKS.open("x") as out:
            print(json.dumps(values, separators=(",", ":")), file=out)
