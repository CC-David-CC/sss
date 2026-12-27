"""Audit verified examples per wall second on the direct packet schedule."""

import argparse
from calendar import timegm
from datetime import datetime
import json
from pathlib import Path
import re

from .reader_substeps import require
from .reader_substeps_field_summary import table
from .reader_substeps_trajectories import ROOT, cohort

WAVES = ((7612,), (7613, 7614))
END = 12288
EXAMPLES = END * 8
RECEIPT = ROOT / "direct-timing.json"


def timestamp(value):
    """Read the dispatch and completion clocks as integer nanoseconds."""
    stamp, ns = value.removesuffix("Z").split(".")
    return timegm(datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%S").timetuple()) * 10**9 + int(ns)


def capture(text, seeds):
    """Keep only relative times and verified endpoint hashes from a private job log."""
    marks = re.findall(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{9}Z$", text, re.M)
    require(len(marks) == 2, "Need both wall clocks")
    start, end = map(timestamp, marks)
    entries = re.findall(r"^verified (\d+)-packet-direct-12288 \['([a-f0-9]{64})',", text, re.M)
    require(sorted(int(seed) for seed, _ in entries) == list(seeds), "Incomplete wave")
    require(end > start, "Clock reversed")
    return dict(seeds=list(seeds), wall_ns=end-start,
                endpoints=[pin for _, pin in sorted(entries)])


def rates(waves, runs):
    """Charge each wave once, through the last verified archive readback."""
    require(tuple(runs) == tuple(seed for wave in WAVES for seed in wave)
            and len(waves) == len(WAVES), "Missing arms")
    clocks, outputs, speeds = [], [], []
    for seeds, wave in zip(WAVES, waves, strict=True):
        require(set(wave) == {"seeds", "endpoints", "wall_ns"} and wave["seeds"] == list(seeds)
                and type(wave["wall_ns"]) is int and wave["wall_ns"] > 0, "Wrong clock or seeds")
        wall = wave["wall_ns"] / 10**9
        blocks = [runs[seed][0] for seed in seeds]
        require(wave["endpoints"] == [r["archive"]["sha256"] for r in blocks]
                and len(set(wave["endpoints"])) == len(seeds), "Wrong archive")
        for seed, b in zip(seeds, blocks, strict=True):
            d, row = b["design"], b["rows"][-1]
            require((d["seed"], d["arch"], d["schedule"], d["start"], row["step"]) ==
                    (seed, "packet", "direct", 0, END) and len(runs[seed]) == 1
                    and b["sha256"] == b["archive"]["sha256"], "Wrong block")
            require(sum(r["interval"].get("C", {}).get("count", 0) for r in b["rows"]) == END,
                    "Exposure mismatch")
            require(0 < row["train_s"] < b["elapsed"] <= wall
                    and 0 < b["archive"]["seconds"] <= wall, "Impossible wall clock")
            clocks.append((seed, f'{row["train_s"]:.2f}', f'{sum(r["probe_s"] for r in b["rows"]):.2f}',
                           f'{b["save_s"]:.2f}', f'{b["archive"]["seconds"]:.2f}',
                           f'{b["elapsed"]:.2f}', f'{EXAMPLES/row["train_s"]:.2f}'))
        total = len(seeds)*EXAMPLES
        speeds.append(total/wall)
        outputs.append((len(seeds), ", ".join(map(str, seeds)), total, f"{wall:.3f}", f"{total/wall:.2f}"))
    return {
        "wall": table("Streams|Seeds|Archived examples|Wall s|Examples/s", outputs),
        "cost": table("Seed|Training s|Probes s|Save s|Relay s|Run s|Training examples/s", clocks),
        "ratio": f"{speeds[1]/speeds[0]:.3f}",
    }


def outcomes(runs):
    rows = []
    for seed, blocks in runs.items():
        scores = blocks[0]["rows"][-1]["scores"]
        for name in ("familiar", "omitted"):
            parts = [scores[p]["native"]["cells"][name]["stages"][-1]
                     for p in ("practice", "validation", "fresh")]
            fresh = parts[-1]
            rows.append((seed, name, *(p["exact"] for p in parts), fresh["strict"],
                         *(fresh["edits"][k]["both"] for k in ("key", "order"))))
    return table("Seed|Order|Practice tables|Validation|Fresh|Fresh strict|Key pair|Reorder pair", rows)


def report(waves):
    runs = cohort("packet", "direct", END)
    return dict(**rates(waves, runs), answers=outcomes(runs))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--logs", nargs=2, type=Path, help="Private serial and concurrent receipts")
    args = parser.parse_args()
    if args.logs:
        data = [capture(path.read_text(), seeds) for path, seeds in zip(args.logs, WAVES, strict=True)]
        report(data)
        with RECEIPT.open("x") as f:
            print(json.dumps(data, separators=(",", ":")), file=f)
    for result in report(json.loads(RECEIPT.read_bytes())).values():
        print(result)


if __name__ == "__main__":
    main()
