"""Verify the crossed lookup schedule and independent row-teaching runs."""

import argparse
import csv
import json
from itertools import product
from pathlib import Path
from random import Random

from sss.records import digest, file_sha256
from sss.suites.ascii_school.evidence_numbers import panels
from sss.suites.ascii_school.structured_schedule import STEPS, indices
from .corruption_results import ARMS, FOLDER, PANEL
from .number_results import FIELDS, PUBLIC, READINGS, STARTS, require

GRID = [("packet", a, b, "clean") for a, b in product((7310, 7311), repeat=2)]
GRID += [(model, s, s, arm) for model, s in (("packet", 7311), ("sequence", 7311),
         ("packet", 7312), ("packet", 7313)) for arm in ARMS
         if (model, s, arm) != ("packet", 7311, "clean")]
CHOICES = [(s, a, c) for s, a, c in product((7311, 7312), STARTS, ("taught", "free", "withdraw"))
           if (s, a, c) != (7312, "continue", "withdraw")]
EXTRA = [(7312, "continue", "taught"), (7312, "continue", "withdraw")]
KEYS = ("originals", "location", "groups", "both", "distinct")
HEADER = ("model", "seed", "order", "training", "step", "panel",
          *(f"{k}_{v}" for k in ARMS for v in KEYS), "copy", "four")
R_HEADER = ("series", "seed", "start", "training", "step",
            *(f"{k}_{v}" for k in ("count", "story") for v in FIELDS))
LOOKUP = FOLDER/"cross.csv"
SELECT = PUBLIC/"row-replication.csv"


def saves(name, rows):
    if name.startswith("records-"):
        stamps = {int(t): key for _, t, _, key in
                  (line.split() for line in rows if line.startswith("saved "))}
    else:
        stamps = {v["step"]: v["checkpoint"] for v in map(json.loads, rows[1:]) if "checkpoint" in v}
    required = [384, 3072, 6144, 12288] if name.startswith("records-") else [384, 1536, 6144, 12288]
    require(list(stamps) == required, "Unexpected saves")
    return stamps


def inputs(folder, runs):
    for name in runs:
        log = folder/"out"/(name+".log")
        stamps = saves(name, log.read_text().splitlines())
        for t, key in stamps.items():
            require(file_sha256(folder/"out"/name/f"step-{t}.pt") == key, "Save mismatch")
        yield name, dict(log=file_sha256(log), steps=stamps)


def jobs():
    return [f"records-{m}-{s}-{o}-{c}" for m, s, o, c in GRID]+[
        f"route-{s}-{a}-{c}" for s, a, c in CHOICES]


def log_rows(base, name, receipt):
    log = base/"out"/(name+".log")
    require(file_sha256(log) == receipt[name]["log"], "Measurement changed since checkpoint audit")
    lines = log.read_text().splitlines()
    require(saves(name, lines) == {int(t): v for t, v in receipt[name]["steps"].items()},
            "Checkpoint receipt mismatch")
    return [json.loads(r) for r in lines if r.startswith("{")]


def lookup(base, receipt):
    starts = {}
    earlier = next(r for r in map(json.loads, (FOLDER.parent/"full-tuning/runs.jsonl").read_text().splitlines())
                   if r["branch"] == "continue")
    orders = {s: digest(indices(s, False)) for s in range(7310, 7314)}
    shared = None
    for model, seed, order, arm in GRID:
        name = f"records-{model}-{seed}-{order}-{arm}"
        header, *rows, end = log_rows(base, name, receipt)
        d = header["design"]
        require((d["model"], d["seed"], d["order_seed"], d["arm"], d["device"], d["parameters"]) ==
                (model, seed, order, arm, "cuda", 30451712), "Design")
        require(d["order"] == orders[order] and end["panel"] == PANEL, "Order or fresh panel")
        if shared is None:
            shared = d["base"], d["validation"]
        require((d["base"], d["validation"]) == shared, "Task changed")
        require(starts.setdefault((model, seed), d["initial"]) == d["initial"] == rows[0]["model"],
                "Initial weights changed")
        if (model, seed, order) == ("packet", 7310, 7310):
            require(all(earlier[k] == d[k] for k in ("seed", "initial", "order", "validation", "parameters"))
                    and earlier["restart"]["model"] != header["restart"]["model"], "Historical contrast")
        for r in rows:
            tests = dict(clean=r["clean"]["24"], **r["controls"])
            yield [model, seed, order, arm, r["step"], "dev",
                   *[tests[k][v] for k in ARMS for v in KEYS],
                   r["clean"]["1"]["groups"], r["clean"]["4"]["groups"]]
        yield [model, seed, order, arm, 12288, "fresh",
               *[end["fresh"][k][v] for k in ARMS for v in KEYS], None, None]
    require(len({starts["packet", s] for s in (7310, 7311)}) == 2, "Identical initialization")


def validate_lookup(rows):
    require(len(GRID) == len(set(GRID)) == 19, "Duplicate or missing run")
    expected = [(*run, t, "dev") for run in GRID for t in STEPS]
    require([tuple(r[:6]) for r in rows if r[5] == "dev"] == expected, "Development grid")
    require([tuple(r[:6]) for r in rows if r[5] == "fresh"] ==
            [(*run, 12288, "fresh") for run in GRID], "Fresh grid")
    require(len(rows) == len(expected)+len(GRID), "Unexpected panel")
    results = {}
    for row in rows:
        x = dict(zip(HEADER, row, strict=True))
        n = 48 if x["panel"] == "dev" else 96
        for test in ARMS:
            orig, loc, ok, both, distinct = [x[f"{test}_{v}"] for v in KEYS]
            require(0 <= ok <= orig <= n and 0 <= loc <= n and
                    max(0, ok+loc-n) <= both <= min(loc, ok) and 1 <= distinct <= 8*n, "Lookup counts")
        require(x["blind_groups"] == 0 and x["blind_distinct"] == 1, "Blind control")
        for k in ("copy", "four"):
            require(0 <= x[k] <= 48 if n == 48 else x[k] is None, "Reduced tasks")
        results[tuple(row[:6])] = x
    return results


def selections(base, receipt, replacement):
    practice, dev = panels()
    design = dict(practice=digest(practice), validation=digest(dev), model="packet",
                  parameters=30482944, total=30483456, device="cuda", steps=12288)
    orders = {}
    for s in (7311, 7312):
        rng = Random(s)
        orders[s] = digest([[rng.sample(range(k, k+384), 4) for k in (0, 384)] for _ in range(12288)])
    for series, runs in (("original", CHOICES), ("repeat", EXTRA)):
        for s, a, c in runs:
            name = f"route-{s}-{a}-{c}"
            if series == "original":
                h, *rows = log_rows(base, name, receipt)
            else:
                h, *rows = map(json.loads, (replacement/(name+".log")).read_text().splitlines())
                require([r["step"] for r in rows if "checkpoint" in r] == [384, 1536, 6144, 12288],
                        "Missing repeat checkpoint")
                for r in rows:
                    if "checkpoint" in r:
                        require(file_sha256(replacement/name/f"step-{r['step']}.pt") == r["checkpoint"],
                                "Changed repeat checkpoint")
            ref = base/"out"/f"num-{s}-packet-{a}-mixed.log"
            with ref.open() as f:
                math = json.loads(next(f))["design"]
            expected = dict(design, order=orders[s], start=a, seed=s, condition=c,
                            text=math["windows"], source=math["source"], lexicon=math["lexicon"])
            require(all(h["design"][k] == value for k, value in expected.items()), "Wrong parent or data")
            for r in rows:
                yield [series, s, a, c, r["step"],
                       *[r[task][k]["groups"] for task in ("count", "story") for k in FIELDS]]


def validate_selection(rows):
    expected = [(series, *run, t) for series, runs in (("original", CHOICES), ("repeat", EXTRA))
                for run in runs for t in READINGS]
    require([tuple(r[:5]) for r in rows] == expected, "Unmatched selection runs")
    results = {}
    for row in rows:
        series, seed, start, treatment, t = row[:5]
        x = dict(zip(R_HEADER, row, strict=True))
        require(all(0 <= v <= 24 for v in row[5:]), "Selection count")
        for task in ("story", "count"):
            a, b, j, oracle, blind = (x[f"{task}_{k}"] for k in
                                      ("location", "learned", "joint", "oracle", "blind"))
            require(blind == 0 and max(0, a+b-24) <= j <= min(a, b), "Joint or blind check")
            require(a < 24 or b == oracle, "Forced answer")
        if treatment == "withdraw" and t <= 384:
            ref = results[series, seed, start, "taught", t]
            require(all(x[k] == ref[k] for k in R_HEADER[5:]), "Unmatched prefix")
        results[tuple(row[:5])] = x
    return results


def read(path, header, verify):
    with path.open(newline="") as f:
        reader = csv.reader(f)
        require(tuple(next(reader)) == header, "Columns")
        return verify([[int(v) if v.isdecimal() else v or None for v in row] for row in reader])


def export(path, header, verify, source):
    rows = list(source)
    verify(rows)
    with path.open("x", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--source", type=Path)
    p.add_argument("--receipt", type=Path)
    p.add_argument("--repeat", type=Path)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    if args.source:
        if not args.output:
            p.error("Provide a private output directory")
        records = (json.loads(args.receipt.read_bytes()) if args.receipt
                   else dict(inputs(args.source, jobs())))
        require(set(records) == set(jobs()), "Incomplete audit")
        export(args.output/LOOKUP.name, HEADER, validate_lookup, lookup(args.source, records))
        if args.repeat:
            export(args.output/SELECT.name, R_HEADER, validate_selection,
                   selections(args.source, records, args.repeat))
    else:
        print(len(read(LOOKUP, HEADER, validate_lookup)), "lookup readings")
        print(len(read(SELECT, R_HEADER, validate_selection)), "row readings")
