"""Check the 12,288-update comparison segments and their same-task intersections."""

import argparse
from collections import Counter
from functools import lru_cache
import gzip
import json
from math import isfinite
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_compose import OMIT, training
from sss.suites.ascii_school.reader_substeps import ENDPOINTS, READINGS, SCHEDULES, SEEDS, batches, panels
from .reader_substeps import SIZES, aggregates, check_boundary, check_cell, pins, require
from .reader_substeps_fields import changes, practice_pin


@lru_cache(maxsize=1)
def composition():
    cases = training(panels(), False, OMIT)
    require(len(cases) == 2304 and not any(r.ops == OMIT for r in cases), "Unexpected C practice")
    return digest([r.inputs() for r in cases])


def read(folder):
    manifest = json.loads((folder/"run.json").read_bytes())
    steps = manifest["design"]["steps"]
    if "row_digests" in manifest:
        require("rows" not in manifest and len(steps) == len(manifest["row_digests"]), "Bad manifest")
        rows = []
        for step, pin in zip(steps, manifest.pop("row_digests"), strict=True):
            row = json.loads(gzip.decompress((folder/f"step-{step}.json.gz").read_bytes()))
            require(row["step"] == step and digest(row) == pin, "Invalid reading")
            rows.append(row)
        manifest["rows"] = rows
    else:
        require("composition" not in manifest["design"], "Missing digest")
        for step, row in zip(steps, manifest["rows"], strict=True):
            require(json.loads((folder/f"step-{step}.json").read_bytes()) == row, "Changed parent step")
    return manifest


def reduce(folder, receipt, earlier=None, *, extension=False):
    run = read(folder)
    pin, size, seconds = receipt.read_text().split()
    run["archive"] = dict(sha256=pin, size=int(size), seconds=float(seconds))
    masks = {}
    prior = None
    if earlier:
        prior = read(earlier)
        require(run["design"]["parent"] == prior["sha256"], "Wrong predecessor")
        aggregates(prior["rows"][-1]["scores"], masks)
    for row in run["rows"]:
        aggregates(row["scores"], masks)
    return verify(run, prior, extension=extension)


def interval(row, plan, cursor, arch):
    counts = Counter(task for task, _ in plan[cursor:row["step"]])
    require(set(counts) == set(row["interval"]), "Missing task")
    for task, n in counts.items():
        observed = row["interval"][task]
        width = 14 if task == "C" else (7 if arch == "packet" else 11)
        require(observed["count"] == n and len(observed["mean"]) == width
                and all(map(isfinite, observed["mean"])), "Changed exposure or metrics")


def check_panels(scores, previous, boundary, final):
    require(set(scores) == set(SIZES), "Split changed")
    for split, panel in scores.items():
        require(set(panel) == ({"fields", "selection", "reuse", "native"} if final else {"fields"})
                and set(panel["fields"]) == ({"26", "29", "30"} if final else {"26"}), "Missing test")
        for key, cell in panel["fields"].items():
            check_cell(cell, SIZES[split], True)
            anchor = previous if key == "26" else boundary
            if anchor:
                changes(anchor[split]["fields"][key], cell)
            else:
                require("change" not in cell, "No prior field")
        if not final:
            continue
        check_boundary(panel, split)
        for name, cell in panel["selection"].items():
            if boundary:
                changes(boundary[split]["selection"][name], cell)
            else:
                require("change" not in cell, "No previous selection")
        for name in ("familiar", "omitted"):
            cells = [("native", "cells", name)]
            cells.extend(("reuse", key, kind, name) for key in ("26", "30") for kind in ("free", "shift", "original"))
            for path in cells:
                current, before = panel, boundary[split] if boundary else None
                for node in path:
                    current = current[node]
                    if boundary:
                        before = before[node]
                if boundary:
                    changes(before, current)
                else:
                    require("change" not in current, "No previous paths")


def verify(run, prior=None, *, extension=False):
    cfg = run["design"]
    seed, schedule, start = cfg["seed"], cfg["schedule"], cfg["start"]
    end = start+12288
    if extension:
        from sss.suites.ascii_school.reader_substeps_persistence import HORIZONS, anchored, plan as continuation
        require(seed in SEEDS and end in HORIZONS and prior is not None and cfg["arch"] == "packet"
                and schedule == "staged", "Unregistered continuation")
        require(anchored(seed, end, prior["sha256"], prior), "Changed anchor")
        steps = tuple(range(start+3072, end+1, 3072))
        plan = continuation(seed, end)
    else:
        require(seed in SEEDS and cfg["arch"] in ("packet", "sequence") and schedule in SCHEDULES
                and end in ENDPOINTS and (schedule != "staged" or start >= 24576)
                and (prior is None) == (start == 0), "Unregistered block")
        steps = tuple(s for s in READINGS if start < s <= end or start == s == 0)
        plan = batches(seed, schedule, end)
    return _verify_plan(run, prior, plan, steps)


def _verify_plan(run, prior, plan, steps):
    cfg, rows, receipt = run["design"], run["rows"], run["archive"]
    schedule, start, end = cfg["schedule"], cfg["start"], len(plan)
    require(cfg["tokens"] == 9830400 and cfg["parameters"] == 30451712 and not cfg["mini"]
            and cfg["device"] == "cuda" and cfg["recompute"] == [1, 2, 3, 5]
            and tuple(cfg["steps"]) == tuple(r["step"] for r in rows) == steps
            and (cfg["panels"], cfg["practice"]) == pins() and cfg["fields"] == practice_pin()
            and cfg["composition"] == composition() and cfg["omitted"] == list(OMIT)
            and cfg["order"] == digest(plan) and cfg["restart"]["split"] == start+1
            and cfg["restart"]["step"] == start+2 and len(bytes.fromhex(cfg["restart"]["model"])) == 32,
            "Unmatched schedule")
    if prior:
        old, endpoint = prior["design"], prior["rows"][-1]
        if schedule == "staged" and start == 24576:
            require(old["start"] == 12288 and "composition" not in old, "Expected field checkpoint")
        else:
            require(old["start"] == start-12288 and old["composition"] == cfg["composition"]
                    and old["omitted"] == cfg["omitted"], "Changed predecessor practice")
        require(cfg["parent"] == prior["sha256"] != run["sha256"] and cfg["boundary"] == endpoint["model"]
                and endpoint["step"] == start and old["order"] == digest(plan[:start])
                and all(cfg[k] == old[k] for k in ("seed", "arch", "schedule", "initial", "parameters", "torch",
                                                   "device", "panels", "practice", "fields", "recompute", "mini"))
                and run["restore_s"] > 0 and run["boundary_s"] > 0, "Broken parent chain")
    else:
        require(cfg["initial"] == rows[0]["model"] and "parent" not in cfg and "boundary" not in cfg
                and run["restore_s"] == run["boundary_s"] == 0, "Different start")
    require(run["sha256"] == receipt["sha256"] and len(bytes.fromhex(run["sha256"])) == 32
            and 365000000 < receipt["size"] < 400000000 and receipt["seconds"] > 0
            and all(run[k] > 0 for k in ("setup_s", "split_s", "save_s", "peak")), "Invalid receipt")
    require(cfg["restart"]["model"] != cfg.get("boundary", cfg["initial"]), "No measured step")
    boundary = previous = prior["rows"][-1]["scores"] if prior else None
    cursor, elapsed, trained = start, 0., 0.
    for row in rows:
        interval(row, plan, cursor, cfg["arch"])
        require(len(bytes.fromhex(row["model"])) == 32 and row["probe_s"] > 0
                and (row["step"] == 0 or row["train_s"] > trained)
                and 0 <= row["train_s"] < row["elapsed"] <= run["elapsed"]
                and row["elapsed"]-elapsed >= row["train_s"]-trained, "Bad elapsed time")
        check_panels(row["scores"], previous, boundary, row["step"] == end)
        previous = row["scores"]
        cursor, elapsed, trained = row["step"], row["elapsed"], row["train_s"]
    return run


def main():
    p = argparse.ArgumentParser()
    p.add_argument("report", type=Path)
    p.add_argument("--parent", type=Path)
    p.add_argument("--source", type=Path)
    p.add_argument("--archive", type=Path)
    p.add_argument("--earlier", type=Path)
    p.add_argument("--extension", action="store_true")
    a = p.parse_args()
    if bool(a.source) != bool(a.archive) or (a.earlier and not a.source):
        p.error("Use a receipt with a private history")
    if a.source:
        run = reduce(a.source, a.archive, a.earlier, extension=a.extension)
        if a.parent:
            verify(run, json.loads(a.parent.read_bytes()), extension=a.extension)
        with a.report.open("x") as out:
            print(json.dumps(run, separators=(",", ":"), allow_nan=False), file=out)
    else:
        run = verify(json.loads(a.report.read_bytes()), json.loads(a.parent.read_bytes()) if a.parent else None,
                     extension=a.extension)
    print(file_sha256(a.report), run["design"]["seed"], run["rows"][-1]["step"])


if __name__ == "__main__":
    main()
