"""Check the P4 continuation stream on CPU before acknowledging any archive."""

import argparse
import json
from pathlib import Path
import sys

from sss.records import digest
from sss.suites.ascii_school.reader_substeps import SEEDS, batches
from sss.suites.ascii_school.reader_substeps_field_switch import (
    FORKS, PINS, STRIDE, check_parent, plan as switched, waves,
)
from sss.suites.ascii_school.reader_substeps_long import ANCHORS, FIELD_STEPS, field_plan
from tools.residual.reader_compose import require
from tools.residual.reader_substeps import SIZES, aggregates, check_boundary, check_cell, pins
from .reader_ba_readback import validate_checkpoint
from .reader_substeps_p4 import STEPS, reference


def verify(folder, parent, seed, start, stream, *, fork=None):
    original = reference(seed, "packet_route", [])
    record = json.loads((folder/"run.json").read_bytes())
    cfg, rows = record["design"], record["rows"]
    prior = json.loads((parent/"run.json").read_bytes())
    before = prior["rows"][-1]
    composing = fork is not None
    extended = composing or start in FIELD_STEPS
    if extended:
        from tools.residual.reader_substeps_fields import practice_pin
        require(cfg["fields"] == practice_pin() and cfg["anchor"] == ANCHORS[seed]
                and (prior["sha256"] if start == 12288 else prior["design"]["anchor"]) == cfg["anchor"],
                "Field identity changed")
    if composing:
        from sss.suites.ascii_school.reader_compose import OMIT
        from tools.residual.reader_substeps_compare import composition
        check_parent(prior, fork, start, seed)
        plan = switched(seed, fork)
        expected = (start+STRIDE,)
        schedule = "p4_compose"
        require(cfg["fork"] == fork and cfg["field_parent"] == PINS[fork][seed]
                and cfg["composition"] == composition() and cfg["omitted"] == list(OMIT)
                and cfg["objective"] == "both" and prior["design"]["order"] == digest(plan[:start])
                and len(rows[0]["interval"]) == 14, "Different composition trajectory")
    else:
        plan = field_plan(seed) if extended else batches(seed, "staged", 12288)
        expected = STEPS[start]
        schedule = "p4_fields" if extended else "p4_resume"
    require(cfg["seed"] == seed and cfg["start"] == start == before["step"]
            and cfg["cell"] == "packet_route" and cfg["schedule"] == schedule
            and cfg["arch"] == "packet" and cfg["root"] == original["sha256"]
            and cfg["initial"] == original["design"]["initial"]
            and cfg["parent"] == prior["sha256"] == (parent/"archive.ok").read_text().split()[0]
            and cfg["device"] == "cuda" and cfg["torch"] == original["design"]["torch"]
            and cfg["parameters"] == 30451712 and not cfg["mini"]
            and tuple(cfg["steps"]) == tuple(r["step"] for r in rows) == expected
            and cfg["order"] == digest(plan[:rows[-1]["step"]])
            and cfg["tokens"] == (rows[-1]["step"]-start)*800
            and (cfg["panels"], cfg["practice"]) == pins()
            and cfg["restart"]["split"] == start+1 and cfg["restart"]["step"] == start+2,
            "Wrong history")
    if start == 2304:
        from .reader_substeps_p4 import original_scores
        require(cfg["parent"] == cfg["root"] and original_scores(record["boundary"]) == before["scores"],
                "Address replay changed")
    else:
        require(record["boundary"] == before["scores"], "Boundary drift")
    for row in rows:
        require(row == json.loads((folder/f'step-{row["step"]}.json').read_bytes()), "Step changed")
    validate_checkpoint(stream.read(400000001), record)
    previous = {}
    for step, panel in [(start, record["boundary"]), *((r["step"], r["scores"]) for r in rows)]:
        require(set(panel) == set(SIZES), "Missing split")
        aggregates(panel, previous)
        for split, item in panel.items():
            check_cell(item["fields"]["26"], SIZES[split], True)
            if step >= 12288:
                for field in ("29", "30"):
                    check_cell(item["fields"][field], SIZES[split], True)
                check_boundary(item, split)
    return record


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("parent", type=Path)
    parser.add_argument("seed", type=int, choices=SEEDS)
    parser.add_argument("start", type=int)
    parser.add_argument("--field-end", type=int, choices=FORKS)
    a = parser.parse_args()
    require(a.start in STEPS if a.field_end is None else (a.field_end, a.start) in waves(), "Wrong block")
    record = verify(a.folder, a.parent, a.seed, a.start, sys.stdin.buffer, fork=a.field_end)
    with (a.folder/"aggregate.checked").open("x") as f:
        json.dump(record, f, allow_nan=False, separators=(",", ":"))
    print("aggregate check", record["sha256"], digest(record), record["elapsed"])


if __name__ == "__main__":
    main()
