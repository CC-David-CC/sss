"""Paired audit of address supervision on independent graphs and initializations."""

import argparse
import json
from pathlib import Path
from random import Random

from sss.records import file_sha256
from sss.suites.ascii_school.reader_address import CELLS, SEEDS, rotation, tables
from .audit_structured_replication import require
from .reader_credit import METRICS, check_run, practice_design, summarize


def compare(a, b):
    """Resample three seeds and 48 tables independently, preserving their crossing."""
    require(len(a) == len(b) == 3 and all(len(v) == 48 and all(
        type(x) is int and 0 <= x <= 24 for x in v) for v in (*a, *b)), "Invalid table counts")
    diff = [[x-y for x, y in zip(i, j, strict=True)] for i, j in zip(a, b, strict=True)]
    rng = Random(7612)
    draws = []
    for _ in range(2000):
        seeds = rng.choices(range(3), k=3)
        indices = rng.choices(range(48), k=48)
        draws.append(sum(diff[s][i] for s in seeds for i in indices))
    draws.sort()
    return dict(delta=list(map(sum, diff)), low=draws[49], high=draws[1949])


def metrics(cell):
    extra = ["route", "route_shift"]
    if cell.startswith("sequence"):
        extra += ["payload", "payload_shift", "relation", "relation_shift"]
    return METRICS[:5]+extra


def schedule(rounds):
    require(1 <= rounds <= len(CELLS), "Invalid rotation")
    return [(s, rotation(s)[i]) for i in range(rounds) for s in SEEDS]


def check(run, seed, cell, design):
    check_run(run, cell, *design, seed, metrics(cell))
    require(run["elapsed"] <= 3600, "Exceeded training budget")


def controls_pass(run):
    for row in run["rows"]:
        for panel in row["scores"].values():
            controls = panel["cells"]["familiar"]["controls"]
            if any(20*controls[k]["strict"] > controls[k]["common"]["families"]
                   for k in ("blind", "constant", "identity", "shifted")):
                return False
    return True


def contrasts(counts):
    result = {}
    for a, refs in (
            ("packet_route", ("packet_route_shift", "packet_baseline", "sequence_route")),
            ("sequence_route", ("sequence_route_shift", "sequence_baseline")),
            ("sequence_payload", ("sequence_route", "sequence_relation", "sequence_payload_shift")),
            ("sequence_relation", ("sequence_relation_shift",))):
        for b in refs:
            if a in counts and b in counts:
                result[a+" minus "+b] = compare(counts[a], counts[b])
    return result


def audit(runs, rounds):
    graphs = tables()
    designs = {s: practice_design(graphs, s) for s in SEEDS}
    paired = {}
    for (seed, cell), r in zip(schedule(rounds), runs, strict=True):
        check(r, seed, cell, designs[seed])
        paired[seed, cell] = r["retention"]
    starts = set()
    for s in SEEDS:
        initial = {r["design"]["initial"] for r in runs if r["design"]["seed"] == s}
        require(len(initial) == 1, "Unmatched initialization")
        starts.update(initial)
    require(len(starts) == 3 and len({r["design"]["torch"] for r in runs}) == 1, "Wrong replication")
    matched = {c: [paired[s, c] for s in SEEDS] for c in CELLS if all((s, c) in paired for s in SEEDS)}
    return contrasts(matched)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--source", type=Path)
    p.add_argument("--rounds", type=int, default=len(CELLS))
    a = p.parse_args()
    if a.source:
        runs = [summarize(a.source/str(seed), cell) for seed, cell in schedule(a.rounds)]
        audit(runs, a.rounds)
        with a.path.open("x") as f:
            for run in runs:
                print(json.dumps(run, allow_nan=False, separators=(",", ":")), file=f)
    runs = list(map(json.loads, a.path.read_bytes().splitlines()))
    effects = audit(runs, a.rounds)
    print(file_sha256(a.path))
    for r in runs:
        print(r["design"]["seed"], r["design"]["cell"], sum(r["retention"]), round(r["elapsed"], 2),
              "controls", controls_pass(r))
    for name, result in effects.items():
        print(name, result)


if __name__ == "__main__":
    main()
