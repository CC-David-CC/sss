"""Additional useful groups per verified wall second after the staged benchmark."""

import argparse
import json
from pathlib import Path
import re

from .reader_substeps import require
from .reader_substeps_field_summary import table
from .reader_substeps_recovery import FOLLOWUP, LABELS, SEEDS, STEPS, audit, window
from .reader_substeps_throughput import timestamp
from .reader_substeps_trajectories import ROOT, extended_cohort

CLOCKS = ROOT/"extension-wall.json"
HISTORY = ROOT/"recovery-73728.json"


def order(end):
    return tuple((s, step) for step in window(end)[1:] for s in SEEDS)


ORDER = order(STEPS[-1])


def capture(text, seed, step, end=STEPS[-1]):
    """Accept a serial launch with exactly one successful, identified readback."""
    marks = re.findall(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{9}Z$", text, re.M)
    lines = [line for line in text.splitlines() if line.startswith("verified ")]
    require(len(marks) == 2 and len(lines) == 1 and (seed, step) in order(end), "Wrong launch")
    m = re.fullmatch(rf"verified {seed}-packet-staged-{step} \['([a-f0-9]{{64}})', '(\d+)', "
                     r"'([0-9.]+)'\] [0-9.]+ [0-9.]+ \d+", lines[0])
    require(m and text.index(marks[0]) < text.index(lines[0]) < text.index(marks[1]), "Wrong readback")
    start, finish = map(timestamp, marks)
    require(0 < finish-start <= 1800*10**9, "Invalid elapsed time")
    return dict(seed=seed, step=step, sha256=m[1], size=int(m[2]), relay=float(m[3]), wall_ns=finish-start)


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


def report(entries, records, end=STEPS[-1]):
    require(tuple((r["seed"], r["step"]) for r in entries) == order(end), "Incomplete serial jobs")
    audit(records, end)
    runs, _ = extended_cohort(end)
    receipts = {(r["seed"], r["step"]): r for r in entries}
    rows, rates = [], []
    for rec in records:
        seed = rec["seed"]
        a, b = (wall(receipts[seed, step], block)
                for step, block in zip(window(end)[1:], runs[seed][-2:], strict=True))
        for family in ("familiar", "omitted"):
            bins = rec["counts"]["fresh"][family]
            new, lost = (bins[LABELS.index(code)] for code in ("011", "100"))
            rows.append((seed, family, f"{a:.3f}", f"{b:.3f}", f"{a+b:.3f}",
                         new, lost, f"{new/(a+b):.5f}", f"{(new-lost)/(a+b):.5f}"))
            if end == FOLLOWUP[-1]:
                for block, seconds in zip(runs[seed][-2:], (a, b), strict=True):
                    row = block["rows"][-1]
                    train = row["train_s"]
                    require(0 < train <= seconds, "Invalid training clock")
                    change = row["scores"]["fresh"]["native"]["cells"][family]["change"]
                    hits = [change[key] for key in ("retained", "gained", "lost")]
                    rates.append((seed, family, row["step"], *hits, f"{train:.3f}", f"{seconds:.3f}",
                                  *(f"{n/t:.5f}" for t in (train, seconds) for n in hits)))
    result = table("Seed|Family|First s|Second s|Total s|011|100|New/s|Balance/s", rows)
    if rates:
        result += "\n\n" + table("Seed|Family|Step|Kept|New|Lost|Train s|Wall s|Kept/train s|"
                                 "New/train s|Lost/train s|Kept/wall s|New/wall s|Lost/wall s", rates)
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--logs", type=Path, nargs=6, help="Private logs in step then seed order")
    p.add_argument("--end", type=int, choices=(STEPS[-1], FOLLOWUP[-1]), default=STEPS[-1])
    args = p.parse_args()
    clocks, history = CLOCKS, HISTORY
    if args.end == FOLLOWUP[-1]:
        clocks, history = ROOT/"persistence-wall.json", ROOT/"recovery-98304.json"
    values = ([capture(path.read_text(), *key, args.end)
               for path, key in zip(args.logs, order(args.end), strict=True)]
              if args.logs else json.loads(clocks.read_bytes()))
    print(report(values, json.loads(history.read_bytes()), args.end))
    if args.logs:
        with clocks.open("x") as out:
            print(json.dumps(values, separators=(",", ":")), file=out)
