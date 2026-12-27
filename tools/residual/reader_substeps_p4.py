"""Audit the six segments that continue the original three address readers."""

import argparse
from copy import deepcopy
from functools import lru_cache
import json
from math import isfinite
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.reader_address import SEEDS
from sss.suites.ascii_school.reader_substeps import batches
from .reader_ba_diagnostic import ADDRESS, original
from .reader_substeps import SIZES, aggregates, check_boundary, check_cell, pins, require
from .reader_substeps_field_summary import table
from .reader_substeps_fields import ROOT, changes

PROBES = {2304: (3072, 4608, 6144), 6144: (9216, 12288)}


@lru_cache(maxsize=1)
def anchors():
    rows = original(["address1.jsonl", *(f"rotation{i}.jsonl" for i in range(2, 11))], ADDRESS)
    return {r["design"]["seed"]: r for r in rows if r["design"]["cell"] == "packet_route"}


def compare(before, boundary, first):
    for split in (("practice", "validation") if first else SIZES):
        cell = deepcopy(boundary[split]["fields"]["26"])
        if first:
            previous = before[split]["cells"]["familiar"]
            del cell["block4"], cell["membership"]
            for stage in cell["stages"]:
                del stage["parts"]
        else:
            previous = before[split]["fields"]["26"]
        # Intersections refer to the previous observation of the OLD block.
        require(cell == {k: v for k, v in previous.items() if k != "change"}, "Boundary mismatch")


def verify(run, parent, seed, start):
    cfg, rows, receipt = run["design"], run["rows"], run["archive"]
    old = parent["design"]
    steps = PROBES[start]
    require(receipt["aggregate"] == digest({k: v for k, v in run.items() if k != "archive"})
            and run["sha256"] == receipt["sha256"] and len(bytes.fromhex(run["sha256"])) == 32
            and 365000000 < receipt["size"] < 400000000 and receipt["seconds"] > 0, "Invalid readback")
    require(cfg["seed"] == seed == old["seed"] and cfg["start"] == start == parent["rows"][-1]["step"]
            and cfg["arch"] == "packet" and cfg["schedule"] == "p4_resume" and cfg["cell"] == "packet_route"
            and cfg["parent"] == parent["sha256"] and cfg["root"] == anchors()[seed]["sha256"]
            and cfg["initial"] == old["initial"] and cfg["torch"] == old["torch"]
            and cfg["parameters"] == 30451712 and cfg["device"] == "cuda" and not cfg["mini"]
            and (cfg["panels"], cfg["practice"]) == pins()
            and cfg["order"] == digest(batches(seed, "staged", 12288)[:steps[-1]])
            and tuple(cfg["steps"]) == tuple(r["step"] for r in rows) == steps
            and cfg["tokens"] == (steps[-1]-start)*800 and cfg["restart"]["split"] == start+1
            and cfg["restart"]["step"] == start+2, "Different address trajectory")
    compare(parent["rows"][-1]["scores"], run["boundary"], start == 2304)
    require(all(run[k] > 0 for k in ("setup_s", "restore_s", "boundary_s", "split_s", "peak", "save_s")),
            "Missing clock")
    before = None
    for step, panel in [(start, run["boundary"]), *((r["step"], r["scores"]) for r in rows)]:
        require(set(panel) == set(SIZES), "Missing split")
        for split, values in panel.items():
            end = step == 12288
            require(set(values["fields"]) == ({"26", "29", "30"} if end else {"26"}), "Missing field")
            for cell in values["fields"].values():
                check_cell(cell, SIZES[split], True)
            if before is not None:
                changes(before[split]["fields"]["26"], values["fields"]["26"])
            if end:
                check_boundary(values, split)
        before = panel
    trained = 0
    for row in rows:
        require(len(bytes.fromhex(row["model"])) == 32 and len(row["interval"]) == 7
                and all(map(isfinite, row["interval"])) and row["probe_s"] > 0
                and trained < row["train_s"] < row["elapsed"] <= run["elapsed"], "Invalid reading")
        trained = row["train_s"]
    return run


def load(end=12288):
    require(end in (6144, 12288), "Unknown endpoint")
    blocks = {s: [] for s in SEEDS}
    previous = anchors()
    for start in PROBES:
        step = PROBES[start][-1]
        records = (ROOT/f"p4-{step}.jsonl").read_bytes().splitlines()
        current = {}
        for seed, line in zip(SEEDS, records, strict=True):
            require(b'"groups"' not in line, "Private flags")
            current[seed] = verify(json.loads(line), previous[seed], seed, start)
            blocks[seed].append(current[seed])
        previous = current
        if step == end:
            break
    return blocks


def report(blocks):
    history, causal, paths, costs = [], [], [], []
    for seed, (first, last) in blocks.items():
        for row in [dict(step=2304, scores=first["boundary"]), *first["rows"], *last["rows"]]:
            scores = row["scores"]
            fit, replay, fresh = (scores[k]["fields"]["26"] for k in ("practice", "validation", "fresh"))
            v = fresh["stages"][-1]
            delta = fresh.get("change", {})
            history.append((seed, f'{row["step"]:,}', fit["stages"][-1]["exact"], replay["stages"][-1]["exact"],
                            replay["membership"]["strict"], fresh["block4"]["right"], v["exact"], v["strict"],
                            *(delta.get(k, "—") for k in ("retained", "lost", "gained"))))
            if row["step"] in (2304, 12288):
                causal.append((seed, f'{row["step"]:,}', v["parts"]["symbol"], v["stop"],
                               *(x for k in ("key", "first", "order", "alternative") for x in
                                 (v["edits"][k]["both"], v["parts"]["pairs"][k]["symbol_flips"]))))
        panel = last["rows"][-1]["scores"]["fresh"]
        for program in ("familiar", "omitted"):
            control = panel["reuse"]["26"]
            free = control["free"][program]
            native = panel["native"]["cells"][program]
            paths.append((seed, program, free["membership"]["n"], free["both"], free["membership"]["strict"],
                          control["shift"][program]["exact"], control["original"][program]["exact"],
                          native["stages"][1]["native"][0], native["stages"][2]["native"][1],
                          native["stages"][-1]["exact"], native["membership"]["strict"]))
        for r in first, last:
            timings = [r[k] for k in ("setup_s", "restore_s", "boundary_s", "split_s")]
            timings.extend([r["rows"][-1]["train_s"], sum(x["probe_s"] for x in r["rows"]), r["save_s"], r["elapsed"]])
            costs.append((seed, r["rows"][-1]["step"], *(f"{v:.2f}" for v in timings), r["archive"]["seconds"]))
    return dict(history=table("Seed|Step|Fit|Replay|Replay strict|Row|Exact|Strict|Kept|Lost|New", history),
                causal=table("Seed|Step|Symbol|Stop|Key both|Flips|Op both|Flips|Order both|Flips|Alt both|Flips", causal),
                paths=table("Seed|Programs|N|Both|Path strict|Shift|Start|Row 1|Row 2|Exact|Strict", paths),
                costs=table("Seed|End|Setup|Restore|Replay|Split|Train|Probe|Save|Elapsed|Archive", costs))


def additions(base, earlier, later):
    require(len(base) == len(earlier) == len(later) > 0 and set(base+earlier+later) <= {0, 1},
            "Incompatible membership")
    return sum(not a and b and c for a, b, c in zip(base, earlier, later, strict=True))


def retained_gains(blocks, directories):
    """Count only new groups that pass at both final readings. Keep all flags private."""
    result = []
    for seed, segments in blocks.items():
        flags = {}
        for segment, directory in zip(segments, directories, strict=True):
            raw = json.loads((directory/str(seed)/"packet_route"/"run.json").read_bytes())
            previous = {}
            for step, scores in [(raw["design"]["start"], raw["boundary"]),
                                 *((row["step"], row["scores"]) for row in raw["rows"])]:
                mask = scores["fresh"]["fields"]["26"]["groups"]
                require(flags.setdefault(step, mask) == mask, "Membership drift")
                aggregates(scores, previous)
            require(digest(raw) == segment["archive"]["aggregate"], "Aggregate mismatch")
        count = additions(flags[2304], flags[9216], flags[12288])
        runner = sum(r["elapsed"] for r in segments)
        timed = runner+sum(r["archive"]["seconds"] for r in segments)
        result.append((seed, count, f"{runner:.2f}", f"{timed:.2f}", f"{count/timed:.4f}"))
    return table("Seed|New retained|Runner|With transfer|New retained/s", result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--segments", nargs=2, type=Path)
    args = parser.parse_args()
    cohort = load()
    if args.segments:
        print(retained_gains(cohort, args.segments))
    else:
        print("\n\n".join(report(cohort).values()))
