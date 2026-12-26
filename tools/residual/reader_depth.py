"""Compare readout interventions by fixed steps, wall time and practice fit."""

import argparse
import json
from pathlib import Path
from random import Random

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_address import SEEDS, tables
from sss.suites.ascii_school.reader_compose import training
from sss.suites.ascii_school.reader_depth import CELLS, SIGNALS, STEPS, rotation
from sss.suites.ascii_school.structured_teaching import PAYLOAD, VALUES
from .audit_structured_replication import require
from .reader_address import compare, controls_pass
from .reader_compose import reduce
from .reader_credit import METRICS, check_run, retained

MEASURES = METRICS[:5]+list(SIGNALS[1:])+["random_overlap"]+[f"fraction_{i}" for i in range(VALUES)]
TIMES = (300, 600, 900, 1200)
THRESHOLDS = (25, 50, 75, 95)


def design(data, seed):
    cases = training(data, True)
    require(len(cases) == 1536 and seed in SEEDS, "Wrong replication")
    rng, labels = Random(seed), Random(10000+seed)
    order = [i for _ in range(24) for i in rng.sample(range(1536), 1536)]
    draws = [PAYLOAD+labels.randrange(VALUES) for _ in order]
    target = [(r.answer(), r.trace()[0]) for r in cases]
    checks = []
    for a, b in zip(STEPS[:-1], STEPS[1:], strict=True):
        start, end = 8*a, 8*b
        counts = [0]*(3+VALUES)
        for i in range(start, end):
            truth, row = target[order[i]]
            previous, support = target[order[i-1 if i % 8 else i+7]]
            counts[0] += truth == previous
            counts[1] += row == support
            counts[2] += truth == draws[i]
            counts[3+draws[i]-PAYLOAD] += 1
        checks.append([n/(end-start) for n in counts])
    return dict(practice=digest([r.inputs() for r in cases]), order=digest(order),
                tables=digest(data), draws=digest(draws)), checks


def summarize(root, cell):
    path = root/cell
    r = reduce(root, cell)
    require(file_sha256(path/"endpoint.pt") == r["sha256"]
            and (path/"endpoint.pt").stat().st_size <= 400_000_000, "Different endpoint")
    flags = [json.loads((path/f"step-{s}.json").read_bytes())["scores"]["validation"]["cells"]
             ["familiar"]["groups"] for s in STEPS]
    r["tables_retained"] = [retained(x, y) for x, y in zip(flags[:-1], flags[1:], strict=True)]
    r["retention"] = r["tables_retained"][-1]
    return r


def cell(row, panel="validation"):
    return row["scores"][panel]["cells"]["familiar"]


def check(r, name, plan, seed):
    pins, fractions = plan
    check_run(r, name, pins, [v[:2] for v in fractions], seed, MEASURES, readings=STEPS)
    require(r["elapsed"] <= 3600 and r["retention"] == r["tables_retained"][-1], "Budget or count mismatch")
    for row, expected, counts in zip(r["rows"][1:], fractions, r["tables_retained"], strict=True):
        v = row["interval"]
        require(all(abs(a-b) < 1e-6 for a, b in zip(v[10:], expected[2:], strict=True))
                and abs(v[9]-(.9*v[5]+.1*v[7])) <= 1e-5*max(1., v[9]), "Invalid random or smooth label")
        require(len(counts) == 48 and all(type(t) is int and 0 <= t <= 24 for t in counts)
                and sum(counts) == cell(row)["change"]["retained"], "Wrong retention by table")


def matches(rows):
    def point(i):
        row = rows[i]
        return dict(step=row["step"], elapsed=row["elapsed"],
                    practice=cell(row, "practice")["stages"][-1]["exact"],
                    strict=cell(row)["stages"][-1]["strict"])

    by_time, by_fit = {}, {}
    for time in TIMES:
        j = max((i for i, row in enumerate(rows) if row["elapsed"] <= time), default=-1)
        by_time[time] = None if j < 1 else dict(**point(j), previous=rows[j-1]["step"],
                                                retained=cell(rows[j])["change"]["retained"])
    for percent in THRESHOLDS:
        i = next((j for j, row in enumerate(rows)
                  if 100*cell(row, "practice")["stages"][-1]["exact"] >= percent*1536), None)
        if i is None:
            by_fit[percent] = None
        else:
            p = point(i)
            nxt = rows[i+1] if i+1 < len(rows) else None
            by_fit[percent] = dict(**p, excess=p["practice"]-percent*1536/100,
                                   retained_next=cell(nxt)["change"]["retained"] if nxt else None)
    return dict(time=by_time, fit=by_fit)


def schedule(rounds):
    require(1 <= rounds <= len(CELLS), "Invalid rotation")
    return [(s, rotation(s)[i]) for i in range(rounds) for s in SEEDS]


def audit(runs, rounds):
    data = tables()
    plans = {s: design(data, s) for s in SEEDS}
    starts, cells = {}, {}
    for (seed, name), r in zip(schedule(rounds), runs, strict=True):
        check(r, name, plans[seed], seed)
        init = r["design"]["initial"]
        require(starts.setdefault(seed, init) == init, "Unmatched start")
        cells[seed, name] = r
    require(len(set(starts.values())) == 3 and len({r["design"]["torch"] for r in runs}) == 1,
            "Unmatched replication")
    comparisons = {}
    for arch in ("packet", "sequence"):
        for a, b in (("shift", "baseline"), ("shift", "correct"), ("shift", "uniform"),
                     ("shift", "random"), ("smooth", "correct")):
            left, right = f"{arch}_{a}", f"{arch}_{b}"
            if not all((s, k) in cells for s in SEEDS for k in (left, right)):
                continue
            for step in (2304, 4608):
                index = STEPS.index(step)-1
                x, y = ([cells[s, k]["tables_retained"][index] for s in SEEDS] for k in (left, right))
                comparisons[f"{left} minus {b} at {step}"] = compare(x, y)
    return comparisons


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--source", type=Path)
    p.add_argument("--rounds", type=int, default=len(CELLS))
    a = p.parse_args()
    if a.source:
        runs = [summarize(a.source/str(s), k) for s, k in schedule(a.rounds)]
        audit(runs, a.rounds)
        with a.path.open("x") as f:
            for r in runs:
                print(json.dumps(r, allow_nan=False, separators=(",", ":")), file=f)
    runs = list(map(json.loads, a.path.read_bytes().splitlines()))
    effects = audit(runs, a.rounds)
    print(file_sha256(a.path))
    for r in runs:
        print(r["design"]["seed"], r["design"]["cell"], controls_pass(r), matches(r["rows"]))
    for k, v in effects.items():
        print(k, v)


if __name__ == "__main__":
    main()
