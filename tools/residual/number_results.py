"""Export aggregate measurements from the fixed packet and arithmetic studies."""

import argparse
import csv
import json
from collections import defaultdict
from itertools import product
from math import isfinite
from pathlib import Path
from random import Random

from sss.records import digest, file_sha256
from sss.suites.ascii_school.evidence_numbers import panels
from sss.suites.ascii_school.number_stories import bank, order, READINGS, SKILLS
from sss.suites.ascii_school.requested_color import questions, schedule
from .number_pilot import PUBLIC, FIELDS, STARTS

SEEDS = (7310, 7311, 7312)
MODES = ("mixed", "numbers", "language")
TREATMENTS = ("taught", "taught-varied", "free", "withdraw", "blind", "shuffled")
TASKS = ("count", "story")
COLORS = ("red", "blue", "green")
QUESTIONS = ("learned", "oracle", "wrong", "fixed")
NUMERIC = [f"num-{s}-{m}-{a}-{kind}" for s, m, a, kind in
           product(SEEDS, ("packet", "sequence"), STARTS, MODES)
           if (s == 7310 and m == "packet") or (kind == "mixed" and (s == 7310 or m == "packet"))]
ROUTED = [f"route-7310-{a}-{c}" for a, c in product(STARTS, TREATMENTS)]


def require(condition, label):
    if not condition:
        raise ValueError(label)


def scores(r):
    result = dict(run=r["run"], step=r["step"], seconds=r["seconds"],
                  positions=r["positions"], supervised=r["supervised"])
    for name in ("clean", "blind", "shuffled"):
        source = r.get(name, {})
        for k in SKILLS:
            result[f"{name}_{k}"] = source.get("scores", {}).get(k)
        for k in SKILLS[:3]:
            result[f"{name}_{k}_pairs"] = source.get("pairs", {}).get(k)
        for k in ("digits", "words"):
            result[f"{name}_two_{k}"] = int(source[k]) if source else None
    for k, n in zip(SKILLS, r.get("practice", [None]*6), strict=True):
        result[f"practice_{k}"] = n
    for k in ("stories", "dialogue"):
        result[f"loss_{k}"] = r.get("language_nll", {}).get(k)
    return result


def routed(r):
    result = dict(run=r["run"], step=r["step"], seconds=r["seconds"])
    for task in TASKS:
        for k in FIELDS:
            val = r[task][k]
            result[f"{task}_{k}"] = val["groups"]
            result[f"{task}_{k}_original"] = val["original"]
            require(len(val["pairs"]) == 4 and all(val["groups"] <= v <= val["original"]
                                                   for v in val["pairs"]), "Invalid paired counts")
        result[f"{task}_distinct"] = r[task]["distinct_first"]
    color = r.get("colors", {})
    result["found"] = color.get("found")
    for k in QUESTIONS:
        values = color.get(k, {})
        result[k] = values.get("groups")
        for name, n in zip(COLORS, values.get("by_color", [None]*3), strict=True):
            result[f"{k}_{name}"] = n
    return result


def export(root, dest, runs):
    practice, val = bank()
    corpus = root/"corpus"
    folder = root/"out"
    expected = dict(lexicon=file_sha256(corpus/"lex.json"), budget="pilot", limits=[4096, 1024],
                    device="cuda", parameters=30482944)
    controls = {k: max(sum(a == b for _, a in v) for b in set(a for _, a in v)) for k, v in val.items()}
    corpora = [file_sha256(corpus/p) for p in ("stories", "dialogue")]
    nums = dict(practice=digest([r for k in SKILLS for r in practice[k]]),
                dev=digest([r for k in SKILLS for r in val[k]]), total=12288,
                controls=controls, shift=8, steps=list(READINGS), corpora=corpora)
    orders = {s: digest(order(practice, s, 12288)) for s in SEEDS}
    rng = Random(7310)
    batches = [[rng.sample(range(k, k+384), 4) for k in (0, 384)] for _ in range(12288)]
    sample, panel = panels()
    route = dict(practice=digest(sample), validation=digest(panel), order=digest(batches),
                 total=30483456, steps=12288)
    receipt = dict(panel=digest(questions()), schedule=digest(list(schedule(batches, 7310))))
    sources, windows, rows = {}, {}, []
    for name in runs:
        path = folder/name
        header, *trace = map(json.loads, path.with_suffix(".log").read_text().splitlines())
        h = header["design"]
        seed, model, start = h["seed"], h["model"], h["start"]
        key = seed, model, start
        if key not in sources:
            base = "pilot" if seed == 7310 else f"seed-{seed}"
            filename = "initial.pt" if start == "zero" else "dialogue-1024.pt"
            sources[key] = file_sha256(folder/f"{base}-{model}"/filename)
        design = dict(expected, source=sources[key])
        if name in NUMERIC:
            design.update(nums, prior=0 if start == "zero" else 5120, order=orders[seed])
            require(name == f"num-{seed}-{model}-{start}-{h['mode']}", "Wrong run")
            text = h["windows"]
            saved = [384, 1536, 3072, 6144, 12288]
        else:
            design.update(route, model="packet")
            suffix = "-varied" if h.get("colors") == "varied" else ""
            require(name == f"route-{seed}-{start}-{h['condition']}{suffix}", "Wrong route")
            if h["condition"] == "taught":
                design.update(colors="varied" if suffix else "red", colors_receipt=receipt)
            text = h["text"]
            saved = [384, 1536, 6144, 12288]
        require(all(h[k] == value for k, value in design.items()), name+" design mismatch")
        require(len(text) == 2 and windows.setdefault(seed, text) == text, "Changed text windows")
        require([r["step"] for r in trace if "checkpoint" in r] == saved, "Missing checkpoint")
        for r in trace:
            if "checkpoint" in r:
                require(file_sha256(path/f"step-{r['step']}.pt") == r["checkpoint"], "Checkpoint changed")
            rows.append((scores if name in NUMERIC else routed)(dict(r, run=name)))
    validate(rows, runs)
    with dest.open("x", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def check_math(row):
    t = row["step"]
    mode = row["run"].split("-")[-1]
    full = t in (0, 32, 128, 384) or t >= 768
    require(row["positions"] == t*{"mixed": 736, "numbers": 480, "language": 256}[mode]
            and row["supervised"] == (0 if mode == "language" else 12*t), "Exposure")
    for prefix in ("clean", "blind", "shuffled", "practice"):
        for k in SKILLS:
            value = row[f"{prefix}_{k}"]
            if not full and prefix != "clean":
                require(value is None, "Unmeasured")
                continue
            require(0 <= value <= 48, "Outside panel")
            if k in SKILLS[:3] and prefix != "practice":
                completed = row[f"{prefix}_{k}_pairs"]
                require(max(0, value-36) <= completed <= value//4, "Operand groups")
        if prefix != "practice" and (full or prefix == "clean"):
            for name, k in (("digits", "addition"), ("words", "words")):
                v = row[f"{prefix}_two_{name}"]
                require(v in (0, 1) and v <= row[f"{prefix}_{k}"] <= 47+v, "2+2")
    for k in ("loss_stories", "loss_dialogue"):
        require(isfinite(row[k]) and row[k] > 0 if full else row[k] is None, "Language loss")


def check_route(row):
    for task in TASKS:
        for k in FIELDS:
            require(0 <= row[f"{task}_{k}"] <= row[f"{task}_{k}_original"] <= 24, "Route counts")
        a, b, j = [row[f"{task}_{k}"] for k in ("location", "learned", "joint")]
        require(max(0, a+b-24) <= j <= min(a, b) and row[f"{task}_blind"] == 0, "Intersection")
        if a == 24:
            require(row[f"{task}_oracle"] == b, "Forced read disagrees")
    if "-taught" in row["run"]:
        require(0 <= row["found"] <= 48 and row["fixed"] == 0, "Constant question")
        for k in QUESTIONS:
            v = [row[f"{k}_{c}"] for c in COLORS]
            require(max(v) <= 48 and max(0, sum(v)-96) <= row[k] <= min(v), "Color groups")
        if row["found"] == 48:
            require(row["learned"] == row["oracle"], "Forced color read")
    else:
        require(all(row[k] is None for k in (*QUESTIONS, "found")), "Unmeasured colors")


def validate(rows, runs):
    require([(r["run"], r["step"]) for r in rows] == list(product(runs, READINGS)), "Missing reading")
    index = defaultdict(dict)
    for r in rows:
        require(isfinite(r["seconds"]) and r["seconds"] >= 0, "Time")
        (check_math if r["run"] in NUMERIC else check_route)(r)
        index[r["run"]][r["step"]] = r
        if r["run"].endswith("-withdraw") and r["step"] <= 384:
            ref = index[r["run"].replace("-withdraw", "-taught")][r["step"]]
            require(all(ref[k] == v for k, v in r.items() if k.startswith(("story_", "count_"))),
                    "Different withdrawal prefix")
    return index


def read(path, runs):
    def decode(k, v):
        if k == "run" or v == "":
            return v or None
        return float(v) if k == "seconds" or k.startswith("loss_") else int(v)
    with path.open(newline="") as f:
        return validate([{k: decode(k, v) for k, v in row.items()} for row in csv.DictReader(f)], runs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("study", choices=("numbers", "selection"))
    parser.add_argument("--source", type=Path)
    parser.add_argument("--dest", type=Path)
    args = parser.parse_args()
    subset = NUMERIC if args.study == "numbers" else ROUTED
    if args.source:
        if not args.dest:
            parser.error("Supply a private output path")
        export(args.source, args.dest, subset)
    print(len(read(args.dest or PUBLIC/(args.study+".csv"), subset)), "verified runs")
