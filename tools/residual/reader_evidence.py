"""Reduce explicit reader runs to aggregate evidence. Never export per-item masks."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_transfer import (
    CAUSAL, NUISANCE, STEPS, VARIANTS, controls, panel, schedule, single,
)


def check_score(row, n):
    m = row["common"]
    if (m["families"] != n or m["total"] != 7*n or m["complete"] != row["strict"]
            or not 0 <= row["strict"] <= row["exact"] <= row["stop"] <= n
            or m["exact"] != row["exact"]+sum(e["correct"] for e in row["edits"].values())
            or set(row["edits"]) != set(VARIANTS[1:])):
        raise ValueError("Bad group counts")
    for kind, names in (("relevant", CAUSAL), ("nuisance", NUISANCE)):
        for name in names:
            e = row["edits"][name]
            if (not row["strict"] <= e["both"] <= min(row["exact"], e["correct"])
                    or not 0 <= e["flips"] <= n or not 0 <= e["correct"] <= n
                    or e["both"] > (e["flips"] if name in CAUSAL else n-e["flips"])):
                raise ValueError("Invalid pair")
        if (m[kind]["pairs"] != n*len(names) or any(m[kind][k] != sum(row["edits"][name][k]
                for name in names) for k in ("both", "flips"))):
            raise ValueError("Wrong aggregate")


def check(run, seed, cell):
    d = run["design"]
    copy = cell.endswith("_copy")
    practice = panel("practice")
    steps = STEPS[:3] if seed == 7410 or copy else STEPS
    if (d["seed"] != seed or d["cell"] != cell or d["parameters"] != 30451712
            or d["practice"] != digest([asdict(single(e) if copy else e) for e in practice])
            or d["order"] != digest(schedule(seed, steps[-1])) or d["steps"] != list(steps)
            or d["tokens"] != steps[-1]*8*(8 if copy else 12) or d["targets"] != steps[-1]*16
            or d["restart"]["step"] != 2 or run["rows"][0]["model"] != d["initial"]
            or [r["step"] for r in run["rows"]] != list(steps)):
        raise ValueError("Different design")
    for row in run["rows"]:
        held = seed != 7410 and row["step"] >= (96 if copy else 576)
        if (("confirmation" in row) != held or not 0 <= row["fit"] <= 576
                or not 0 <= row["train_s"] <= row["elapsed"] <= run["elapsed"]):
            raise ValueError("Invalid reading")
        for split in ("validation", "confirmation") if held else ("validation",):
            for key in ("pairs", "atoms"):
                groups = panel(split, key == "atoms")
                point = row[split][key]
                if (point["panel"] != digest([g[k].tokens() for g in groups for k in VARIANTS])
                        or point["controls"] != controls(groups) or len(point["stages"]) != (1 if copy else 4)
                        or set(point.get("patches", {})) != (set() if copy else {"oracle","wrong","mask","exchange"})):
                    raise ValueError("Wrong panel or controls")
                for score in [*point["stages"], *point.get("patches", {}).values()]:
                    check_score(score, len(groups))


def reduce_run(root, seed, cell):
    src = root/str(seed)/cell
    run = json.loads((src/"run.json").read_bytes())
    if file_sha256(src/"endpoint.pt") != run["sha256"]:
        raise ValueError("Broken checkpoint seal")
    seen, previous = {}, {}
    for row in run["rows"]:
        if row != json.loads((src/f'step-{row["step"]}.json').read_bytes()):
            raise ValueError("Different measurement")
        for split in ("validation", "confirmation"):
            for name, point in row.get(split, {}).items():
                key = split, name
                bits = point.pop("groups")
                hits = {i for i, ok in enumerate(bits) if ok}
                final = point["stages"][-1]
                if (len(bits) != final["common"]["families"] or not set(bits) <= {0, 1}
                        or len(hits) != final["strict"]):
                    raise ValueError("Bad mask")
                if key in previous:
                    before = previous[key]
                    point["transition"] = dict(retained=len(hits & before), lost=len(before-hits),
                                               gained=len(hits-before), recovered=len((hits-before) & seen[key]))
                previous[key] = hits
                seen.setdefault(key, set()).update(hits)
    check(run, seed, cell)
    return run


def smoke(rows):
    for run, cell in zip(rows, ("sequence_on","packet_on"), strict=True):
        check(run, 7410, cell)
    if rows[0]["design"]["initial"] != rows[1]["design"]["initial"]:
        raise ValueError("Unpaired starts")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("report", type=Path)
    p.add_argument("--source", type=Path)
    args = p.parse_args()
    if args.source:
        runs = [reduce_run(args.source, 7410, c) for c in ("sequence_on", "packet_on")]
        smoke(runs)
        with args.report.open("x") as f:
            for r in runs:
                print(json.dumps(r, allow_nan=False, separators=(",", ":")), file=f)
    rows = list(map(json.loads, args.report.read_bytes().splitlines()))
    smoke(rows)
    print(file_sha256(args.report))
    for r in rows:
        a = r["rows"][-1]
        print(r["design"]["cell"], a["fit"], round(a["train_s"], 2), round(r["elapsed"], 2))
        for name, pt in a["validation"].items():
            v = pt["stages"][-1]
            print(name, v["exact"], v["strict"], v["top"], v["location"],
                  [(k, e["both"], e["flips"]) for k, e in v["edits"].items()])


if __name__ == "__main__":
    main()
