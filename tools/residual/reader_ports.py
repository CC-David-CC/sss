"""Reduce the independent 96-step validation cells without exporting family masks."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_ports import controls, panels, practice, schedule
from sss.suites.ascii_school.reader_transfer import VARIANTS
from .reader_evidence import check_score

ORDER = ("sequence_on-grounded", "packet_on-grounded", "packet_on-control", "sequence_on-control")


def reduce(root, key):
    directory = root/"7510"/key
    run = json.loads((directory/"run.json").read_bytes())
    if file_sha256(directory/"endpoint.pt") != run["sha256"]:
        raise ValueError("Unmatched checkpoint")
    for row in run["rows"]:
        if json.loads((directory/f'step-{row["step"]}.json').read_bytes()) != row:
            raise ValueError("Different probe")
        for panel in row["validation"].values():
            flags = panel.pop("groups")
            if (not set(flags) <= {0, 1} or len(flags) != panel["stages"][-1]["common"]["families"]
                    or sum(flags) != panel["stages"][-1]["strict"]):
                raise ValueError("Different groups")
    return run


def audit(runs):
    starts = {}
    data = panels(7510, "validation")
    for key, run in zip(ORDER, runs, strict=True):
        cell, mode = key.split("-")
        d = run["design"]
        hashes = [digest([asdict(e) for e in b]) for b in practice(7510, mode)]
        if ((d["seed"], d["cell"], d["curriculum"]) != (7510, cell, mode)
                or d["practice"] != hashes or d["order"] != digest(schedule(7510, 1))
                or d["parameters"] != 30451712 or d["steps"] != [0, 96] or d["restart"]["step"] != 2
                or d["tokens"] != 8448 or d["targets"] != 1536 or d["initial"] != run["rows"][0]["model"]
                or run["peak"] <= 0 or run["save_s"] <= 0):
            raise ValueError("Different smoke design")
        starts[key] = d["initial"]
        for row, step in zip(run["rows"], (0, 96), strict=True):
            if ("confirmation" in row or row["step"] != step or set(row["validation"]) != set(data)
                    or not 0 <= row["fit"][0] <= 576 or not 0 <= row["fit"][1] <= 192
                    or not 0 <= row["train_s"] <= row["elapsed"] <= run["elapsed"]):
                raise ValueError("Unexpected measurement")
            for name, groups in data.items():
                p = row["validation"][name]
                if ("groups" in p or p["panel"] != digest([g[k].tokens() for g in groups for k in VARIANTS])
                        or p["controls"] != controls(groups) or len(p["stages"]) != 4
                        or set(p["patches"]) != {"oracle", "wrong", "mask", "exchange"}
                        or set(p["direct"]) != {"native", "helper", "oracle", "wrong"}):
                    raise ValueError("Invalid validation panel")
                for scores in [p["copy"], *p["stages"], *p["patches"].values(), *p["direct"].values()]:
                    check_score(scores, len(groups))
                direct = p["direct"]
                last = p["stages"][-1]
                if (direct["oracle"]["strict"] != len(groups) or direct["wrong"]["exact"]
                        or last["location"] != direct["helper"]["exact"]
                        or last["top"] != direct["native"]["exact"]):
                    raise ValueError("Bad extraction")
    if len(set(starts.values())) != 1:
        raise ValueError("Unmatched starts")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("report", type=Path)
    p.add_argument("--source", type=Path)
    args = p.parse_args()
    if args.source:
        runs = [reduce(args.source, key) for key in ORDER]
        audit(runs)
        with args.report.open("x") as f:
            for r in runs:
                print(json.dumps(r, allow_nan=False, separators=(",", ":")), file=f)
    runs = list(map(json.loads, args.report.read_bytes().splitlines()))
    audit(runs)
    print(file_sha256(args.report))
    for key, run in zip(ORDER, runs, strict=True):
        row = run["rows"][-1]
        print(key, row["fit"], round(row["train_s"], 2), round(run["elapsed"], 2))
        for k, z in row["validation"].items():
            last = z["stages"][-1]
            print(k, last["exact"], last["strict"], z["copy"]["exact"], last["location"],
                  last["top"], last["edits"]["switch"]["both"], last["edits"]["irrelevant"]["flips"],
                  {m: p["strict"] for m, p in z["patches"].items()})


if __name__ == "__main__":
    main()
