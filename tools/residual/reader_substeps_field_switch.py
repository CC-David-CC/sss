"""Check native composition waves against their own field fork and actual prefix."""

import argparse
import json
from math import isfinite

from sss.records import digest
from sss.suites.ascii_school.reader_compose import OMIT
from sss.suites.ascii_school.reader_substeps import SEEDS
from sss.suites.ascii_school.reader_substeps_field_switch import (
    FORKS, PINS, STRIDE, check_parent, plan, waves,
)
from .reader_substeps import require
from .reader_substeps_compare import check_panels, composition
from .reader_substeps_fields import ROOT
from .reader_substeps_control_pairs import EDITS, NEGATIVES
from .reader_substeps_field_summary import table
from .reader_ba_diagnostic import locations
from .reader_substeps_long import load as field_history, without_changes


def verify(run, previous, seed, fork, start):
    check_parent(previous, fork, start, seed)
    cfg, receipt = run["design"], run["archive"]
    prior, last = previous["design"], previous["rows"][-1]
    end = start+STRIDE
    order = plan(seed, fork)
    shared = ("seed", "arch", "cell", "initial", "parameters", "device", "torch", "mini",
              "panels", "practice", "fields", "root", "anchor")
    require(cfg["schedule"] == "p4_compose" and cfg["fork"] == fork
            and cfg["field_parent"] == PINS[fork][seed] and cfg["parent"] == previous["sha256"]
            and cfg["start"] == start and cfg["steps"] == [end] and cfg["tokens"] == 800*STRIDE
            and all(cfg[k] == prior[k] for k in shared)
            and cfg["objective"] == "both" and cfg["omitted"] == list(OMIT)
            and cfg["composition"] == composition() and cfg["order"] == digest(order[:end])
            and prior["order"] == digest(order[:start]), "Changed fork or practice")
    proof = cfg["restart"]
    require(proof["split"] == start+1 and proof["step"] == start+2
            and len(bytes.fromhex(proof["model"])) == 32 and proof["model"] != last["model"]
            and run["boundary"] == without_changes(last["scores"]), "Different restart or replay")
    require(receipt["aggregate"] == digest({k: v for k, v in run.items() if k != "archive"})
            and receipt["sha256"] == run["sha256"] != cfg["parent"]
            and len(bytes.fromhex(receipt["run_sha256"])) == 32
            and len(bytes.fromhex(run["sha256"])) == 32 and 365000000 < receipt["size"] < 400000000
            and isfinite(receipt["seconds"]) and receipt["seconds"] > 0, "Different readback")
    row, = run["rows"]
    require(row["step"] == end and len(bytes.fromhex(row["model"])) == 32
            and len(row["interval"]) == 14 and all(map(isfinite, row["interval"]))
            and all(isfinite(run[k]) and run[k] > 0 for k in
                    ("setup_s", "restore_s", "boundary_s", "split_s", "save_s", "elapsed", "peak"))
            and row["probe_s"] > 0 and 0 < row["train_s"] < row["elapsed"] <= run["elapsed"],
            "Changed reading or clock")
    check_panels(row["scores"], run["boundary"], run["boundary"], True)
    return run


def load(fork, end):
    """Check all three trajectories through one registered wave of the selected fork."""
    require((fork, end-STRIDE) in waves(), "Unregistered endpoint")
    previous = {s: blocks[-1] for s, blocks in field_history(fork).items()}
    blocks = {s: [] for s in SEEDS}
    for start in range(fork, end, STRIDE):
        lines = (ROOT/f"switch-{fork}-{start+STRIDE}.jsonl").read_bytes().splitlines()
        for seed, line in zip(SEEDS, lines, strict=True):
            require(not any(k in line for k in (b'"groups"', b'"outputs"', b'/mnt/', b'/home/', b'.fifo')),
                    "Private recording")
            current = verify(json.loads(line), previous[seed], seed, fork, start)
            blocks[seed].append(current)
            previous[seed] = current
    return blocks


def symbols(stage, n):
    """Only correct stops can contribute to exact, with the rest unresolved."""
    exact, stop = stage["exact"], stage["stop"]
    require(0 <= exact <= stop <= n, "Impossible stopped answer")
    return str(exact) if stop == n else f"{exact}–{exact+n-stop}"


def single_reads(panels, seed):
    """Separate a location failure from a lost symbol or stop after the change."""
    for prompt, cell in sorted(panels["fresh"]["fields"].items()):
        q = cell["stages"][-1]
        p = q["parts"]
        yield (seed, prompt, cell["block4"]["right"], p["symbol"], q["stop"], q["exact"],
               p["symbol_only"], p["stop_only"], p["neither"], q["strict"])


def exposure(early, late):
    """Describe the last matched wave. These are counts, without a retention requirement."""
    require(tuple(early) == tuple(late) == SEEDS, "Missing seed")
    steps = len(early[SEEDS[0]]) * STRIDE
    require(0 < steps <= 24576, "Outside shared stream")
    rows = []
    for seed in SEEDS:
        panels = []
        for fork, histories in zip(FORKS, (early, late), strict=True):
            blocks = histories[seed]
            require(len(blocks) * STRIDE == steps, "Unequal composition practice")
            run = blocks[-1]
            cfg = run["design"]
            require(cfg["seed"] == seed and cfg["fork"] == fork
                    and run["rows"][0]["step"] == fork + steps, "Mismatched wave")
            panels.append(run["rows"][0]["scores"]["fresh"]["native"]["cells"])
        for family in ("familiar", "omitted"):
            pair = []
            for panel in panels:
                cell = panel[family]
                loc, final = locations(cell, "native"), cell["stages"][-1]
                pair.append((loc["second"], loc["exact_both"], final["exact"], final["strict"]))
            counts = [v for a, b in zip(*pair, strict=True) for v in (a, b, b-a)]
            rows.append((seed, family, *counts))
    return table("Seed|Family|Row 2 early|Late|Δ|Exact at both early|Late|Δ|"
                 "Exact early|Late|Δ|Strict early|Late|Δ", rows)


def report(runs):
    """Show a single three-seed wave. Adjacent changes do not define a milestone."""
    require(tuple(runs) == SEEDS, "Incomplete cohort")
    entries = [blocks[-1] for blocks in runs.values()]
    fork, start = (entries[0]["design"][k] for k in ("fork", "start"))
    require((fork, start) in waves(), "Wrong wave")
    answers, edits, depth, retention, checks, cost = [], [], [], [], [], []
    for seed, run in zip(SEEDS, entries, strict=True):
        cfg, row = run["design"], run["rows"][0]
        require((cfg["seed"], cfg["fork"], cfg["start"], row["step"]) ==
                (seed, fork, start, start+STRIDE), "Mismatched waves")
        panels = row["scores"]
        fresh = panels["fresh"]
        for name in ("familiar", "omitted"):
            key = seed, name
            cell = fresh["native"]["cells"][name]
            n = cell["membership"]["n"]
            q = cell["stages"][-1]
            loc = locations(cell, "native")
            practice, replay = [panels[k]["native"]["cells"][name]["stages"][-1]
                                for k in ("practice", "validation")]
            change = cell["change"]
            answers.append((*key, practice["exact"], replay["exact"], replay["strict"],
                            loc["first"], loc["second"], loc["both"], loc["exact_both"],
                            symbols(q, n), q["stop"], q["exact"], q["strict"], change["retained"],
                            change["lost"], change["gained"]))
            edits.append((*key, *(q["edits"][k][t] for k in EDITS for t in ("both", "flips")),
                          q["common"]["distinct"], q["common"]["most_common"],
                          q["repeated"]["n"], q["repeated"]["exact"]))
            checks.append((*key, *(cell["controls"][k]["strict"] for k in ("solver", *NEGATIVES))))
            for layer, part in zip((2, 4, 6, 8), cell["stages"], strict=True):
                depth.append((*key, layer, *part["native"], *part["helper"], part["exact"],
                              part["strict"], f'{part["margin"]:.3f}', f'{part["loss"]:.3f}'))
        v = fresh["fields"]["26"]
        conflict = fresh["selection"]["conflict"]
        path = fresh["reuse"]["30"]
        loop = path["free"]["omitted"]
        retention.append((seed, v["membership"]["strict"], v["change"]["lost"],
                          conflict["membership"]["strict"], conflict["change"]["lost"],
                          loop["first"], loop["both"], loop["membership"]["strict"],
                          loop["change"]["lost"], path["shift"]["omitted"]["exact"],
                          path["original"]["omitted"]["exact"]))
        times = [run[k] for k in ("setup_s", "restore_s", "boundary_s", "split_s")]
        times.extend([row["train_s"], row["probe_s"], run["save_s"], run["elapsed"]])
        cost.append((seed, *(f"{t:.2f}" for t in times), run["archive"]["seconds"]))
    return dict(
        answers=table("Seed|Family|Practice|Replay|Replay strict|Row 1|Row 2|Both|Exact there|Symbol|Stop|"
                      "Fresh|Strict|Kept|Lost|New", answers),
        edits=table("Seed|Family|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|"
                    "Distinct|Mode|Repeated|Exact there", edits),
        depth=table("Seed|Family|Block|Row 1|Row 2|Trace 1|Trace 2|Exact|Strict|Margin|NLL", depth),
        retention=table("Seed|V|Lost|Field|Lost|First|Both calls|Path strict|Lost|Shift|Start", retention),
        checks=table("Seed|Family|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse", checks),
        singles=table("Seed|Prompt|Row|Symbol|Stop|Exact|Symbol only|Stop only|Neither|Strict",
                      [item for seed, run in zip(SEEDS, entries, strict=True)
                       for item in single_reads(run["rows"][0]["scores"], seed)]),
        cost=table("Seed|Setup|Restore|Replay|Split|Train|Probe|Save|Run|Archive", cost))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("fork", type=int, choices=FORKS)
    parser.add_argument("end", type=int)
    parser.add_argument("--pair", action="store_true", help="Compare with the earlier field fork")
    args = parser.parse_args()
    if args.pair and args.fork != FORKS[-1]:
        parser.error("--pair needs the late field endpoint")
    current = load(args.fork, args.end)
    print("\n\n".join(report(current).values()))
    if args.pair:
        print()
        print(exposure(load(FORKS[0], FORKS[0] + args.end - args.fork), current))
