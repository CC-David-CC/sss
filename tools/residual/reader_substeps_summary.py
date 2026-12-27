"""Summarize complete, verified staged packet cohorts. No access to individual replies."""

import argparse
import json
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.reader_address import SEEDS, order
from .reader_ba_diagnostic import ADDRESS, original
from .reader_substeps import SIZES, STEPS, require, verify


def read(row, split):
    return row["scores"][split]["fields"]["26"]


def milestones(rows):
    """Earliest consecutive high fit and retained success, using no later window to replace them."""
    require(tuple(row["step"] for row in rows) == STEPS, "Incomplete trajectory")
    fit = [read(row, "practice")["stages"][-1]["exact"]*20 >= 19*SIZES["practice"] for row in rows]
    gates = [all(read(row, s)["change"]["retained"]*10 >= 9*SIZES[s]
                 for s in ("fresh", "validation")) for row in rows[1:]]
    starts = [i for i in range(1, len(rows)) if fit[i-1] and fit[i]]
    first = starts[0] if starts else None
    reached = gates.index(True)+1 if any(gates) else None
    sustained = reached is not None and all(gates[reached-1:])
    delayed = (first is not None and sustained and STEPS[reached]-STEPS[first] >= 3072
               and all(2*read(rows[j], "fresh")["membership"]["strict"] < SIZES["fresh"]
                       for j in (first-1, first)))
    return dict(fit=STEPS[first] if first else None, retained=STEPS[reached] if reached else None,
                sustained=sustained, delayed=delayed)


def load(paths):
    runs = [verify(json.loads(p.read_bytes())) for p in paths]
    require(tuple(r["design"]["seed"] for r in runs) == SEEDS
            and {r["design"]["arch"] for r in runs} == {"packet"}
            and len({r["design"]["torch"] for r in runs}) == 1, "Not a matched packet cohort")
    return runs


def compare(runs):
    prior = original(["address1.jsonl", *(f"rotation{i}.jsonl" for i in range(2, 11))], ADDRESS)
    for run in runs:
        cfg = run["design"]
        seed = cfg["seed"]
        old, = [r for r in prior if r["design"]["seed"] == seed and r["design"]["cell"] == "packet_route"]
        require(old["design"]["order"] == digest(order(seed)) and old["design"]["practice"] == cfg["practice"],
                "First 2,304 inputs differ")
        scores = old["rows"][-1]["scores"]["validation"]["cells"]["familiar"]["stages"][-1]
        yield seed, old["design"]["initial"] == cfg["initial"], (
            old["design"]["restart"]["model"] == cfg["restart"]["model"]), scores["exact"], (
            read(run["rows"][STEPS.index(2304)], "validation")["stages"][-1]["exact"])


def report(runs):
    lines = []

    def table(columns, entries):
        lines.append("|"+"|".join(columns)+"|")
        lines.append("|"+"---:|"*len(columns))
        for entry in entries:
            require(len(entry) == len(columns), "Wrong table width")
            lines.append("|"+"|".join(map(str, entry))+"|")
        lines.append("")

    table(["Updates", "7612 fit", "7612 strict", "7613 fit", "7613 strict", "7614 fit", "7614 strict"],
          [(f"{step:,}", *(v for run in runs for v in
            (read(run["rows"][i], "practice")["stages"][-1]["exact"],
             read(run["rows"][i], "fresh")["membership"]["strict"]))) for i, step in enumerate(STEPS)])
    table(["Seed", "Same start", "Same step 2", "P4", "New"], compare(runs))
    summary, changes, stages, edits, paths, costs = [], [], [], [], [], []
    for run in runs:
        seed, rows = run["design"]["seed"], run["rows"]
        m = milestones(rows)
        summary.append((seed, m["fit"], m["retained"], m["sustained"], m["delayed"]))
        for split, n in SIZES.items():
            cell = read(rows[-1], split)
            delta = cell["change"]
            changes.append((seed, split, n, cell["stages"][-1]["exact"], cell["membership"]["strict"],
                            delta["retained"], delta["lost"], delta["gained"]))
        final = rows[-1]["scores"]["fresh"]
        value = final["fields"]["26"]
        for layer, b in zip((2, 4, 6, 8), value["stages"], strict=True):
            p = b["parts"]
            stages.append((seed, layer, p["key"], p["operation"], p["row"], b["helper"][0], p["symbol"],
                           b["stop"], b["exact"], f'{b["margin"]:.3f}'))
        last = value["stages"][-1]
        for name, pair in last["edits"].items():
            parts = last["parts"]["pairs"][name]
            edits.append((seed, name, pair["both"], parts["symbol_both"], parts["symbol_flips"], pair["flips"]))
        for name in ("familiar", "omitted"):
            calls = final["reuse"]["26"]
            free = calls["free"][name]
            native = final["native"]["cells"][name]["stages"][-1]
            paths.append((seed, name, free["membership"]["n"], free["first"], free["both"],
                          free["membership"]["strict"], calls["shift"][name]["exact"],
                          calls["original"][name]["exact"], native["exact"], native["strict"]))
        costs.append((seed, *(f"{v:.3f}" for v in (run["setup_s"], run["split_s"], rows[-1]["train_s"],
                     sum(r["probe_s"] for r in rows), run["save_s"], run["elapsed"], run["archive"]["seconds"]))))
    table(["Seed", "Fit", "Retained", "Sustained", "Delayed"], summary)
    table(["Seed", "Panel", "N", "Exact", "Strict", "Retained", "Lost", "Gained"], changes)
    table(["Seed", "Block", "Key", "Op", "Joint row", "Trace", "Symbol", "Stop", "Both", "Margin"], stages)
    table(["Seed", "Edit", "Both exact", "Both symbols", "Symbol flips", "Response flips"], edits)
    table(["Seed", "Programs", "N", "First", "Both", "Path strict", "Shift exact", "Start exact",
           "Native exact", "Native strict"], paths)
    table(["Seed", "Setup", "Split", "Updates", "Probes", "Save", "Elapsed", "Archive"], costs)
    return "\n".join(lines)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("runs", type=Path, nargs=3)
    print(report(load(p.parse_args().runs)))


if __name__ == "__main__":
    main()
