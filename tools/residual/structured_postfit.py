"""Pair the two longer packet trajectories without publishing per-family masks."""

import argparse
import json
from pathlib import Path
from random import Random

from sss.records import digest
from .audit_structured_delayed import (
    BRANCHES, STEPS, audit, check_row, compact, comparable, milestones, read, require,
)

POST = STEPS+(15360, 18432, 21504, 24576, 30720, 36864, 43008, 49152)


def order():
    rng = Random(7310)
    return digest([v for _ in range(512) for v in rng.sample(range(768), 768)])


def anchors(run, parent):
    require(all(run[k] == parent[k] for k in ("branch", "seed", "records", "parameters", "initial",
                                              "restart", "validation", "practice", "torch")),
            "Changed pilot design")
    require(tuple(row["step"] for row in parent["rows"]) == STEPS, "Different pilot schedule")
    require(len(run["rows"]) >= len(STEPS), "Incomplete replay")
    for prior, now in zip(parent["rows"], run["rows"][:len(STEPS)], strict=True):
        require(comparable(prior) == comparable(now), f'Pilot mismatch at {now["step"]}')


def retained(rows):
    a, b = rows[-2:]
    require((a["step"], b["step"]) == POST[-2:], "Missing final pair")
    x, y = a["groups"], b["groups"]
    require(len(x) == len(y) == 48 and set(x+y) <= {0, 1}, "Malformed group mask")
    return [int(i and j) for i, j in zip(x, y, strict=True)]


def contrast(left, right):
    require(len(left) == len(right) == 48, "Incomplete pair")
    a = sum(x and not y for x, y in zip(left, right, strict=True))
    b = sum(y and not x for x, y in zip(left, right, strict=True))
    return dict(both=sum(left)-a, continue_only=a, full_ft_only=b, neither=48-sum(left)-b,
                continue_minus_full_ft=a-b)


def reduce_one(path, parent):
    info, raw = read(path)
    require(tuple(info["schedule"]) == POST and tuple(r["step"] for r in raw) == POST,
            "Missing schedule")
    run = {k: info[k] for k in ("branch", "seed", "records", "parameters", "initial", "restart",
                                "validation", "order", "practice", "train_tokens", "torch")}
    run["rows"] = [compact(r, raw[i-1] if i else None) for i, r in enumerate(raw)]
    anchors(run, parent)
    run["milestones"] = milestones(run["rows"])
    return run, retained(raw)


def verify(result):
    runs = result["runs"]
    require(tuple(d["branch"] for d in runs) == BRANCHES[:2], "Incomplete comparison")
    pin = order()
    for run, pilot in zip(runs, audit()[:2], strict=True):
        anchors(run, pilot)
        require(run["order"] == pin and run["train_tokens"] == POST[-1]*800,
                "Changed practice or exposure")
        require(tuple(r["step"] for r in run["rows"]) == POST, "Missing checkpoint")
        old = None
        for row in run["rows"]:
            check_row(row, old, run["branch"])
            old = row
        require(run["milestones"] == milestones(run["rows"]), "Wrong milestones")
    p = result["paired"]
    a, b = [run["rows"][-1]["groups_change"]["retained"] for run in runs]
    n = [p[k] for k in ("both", "continue_only", "full_ft_only", "neither")]
    require(sum(n) == 48 and all(type(x) is int and x >= 0 for x in n)
            and a == n[0]+n[1] and b == n[0]+n[2] and p["continue_minus_full_ft"] == a-b,
            "Broken paired outcome")
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("report", type=Path)
    p.add_argument("--paths", nargs=2, type=Path)
    args = p.parse_args()
    if args.paths:
        runs, masks = zip(*(reduce_one(path, parent) for path, parent in
                            zip(args.paths, audit()[:2], strict=True)), strict=True)
        result = verify(dict(runs=runs, paired=contrast(*masks)))
        with args.report.open("x") as f:
            print(json.dumps(result, separators=(",", ":"), allow_nan=False), file=f)
    result = verify(json.loads(args.report.read_bytes()))
    print(result["paired"])
    for run in result["runs"]:
        print(run["branch"], run["milestones"])


if __name__ == "__main__":
    main()
