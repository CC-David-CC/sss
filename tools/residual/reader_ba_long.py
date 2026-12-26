"""Independently replay exposure, controls and retention for continued BA readers."""

import argparse
import json
from math import isfinite
from pathlib import Path
from random import Random

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_address import SEEDS, tables
from sss.suites.ascii_school.reader_ba_long import BLOCKS, REFERENCE
from sss.suites.ascii_school.reader_compose import training
from .audit_structured_replication import require
from .reader_address import compare
from .reader_compose import reduce
from .reader_ordered import audit, census, check_panel, controls_pass, retained, schedule


def replay(data, seed, start):
    requests = training(data, False, (1, 0))
    targets = [(r.answer(), *r.trace()) for r in requests]
    rng = Random(seed)
    steps = BLOCKS[start]
    draws = [i for _ in range((steps[-1]+287)//288) for i in rng.sample(range(len(targets)), len(targets))]
    overlaps = []
    for a, b in zip((start, *steps[:-1]), steps, strict=True):
        counts = [0]*5
        for pos in range(8*a, 8*b):
            y, u, v = targets[draws[pos]]
            z, w, x = targets[draws[pos-1 if pos%8 else pos+7]]
            for k, hit in enumerate((y == z, u == w, v == x, (u, v) == (w, x), u == v)):
                counts[k] += hit
        overlaps.append([count/(8*(b-a)) for count in counts])
    return digest(draws[:8*start]), digest(draws[:8*steps[-1]]), overlaps


def summarize(folder, cell):
    result = reduce(folder, cell)
    last = result["rows"][-2:]
    masks = [json.loads((folder/cell/f'step-{r["step"]}.json').read_bytes())["scores"]
             ["validation"]["cells"]["omitted"]["groups"] for r in last]
    result["retention"] = retained(*masks)
    return result


def check(run, parent, start, plan, dimensions):
    prefix, order, overlaps = plan
    steps = BLOCKS[start]
    cfg = run["design"]
    source = parent["design"]
    proof = cfg["restart"]
    expected = dict(source, start=start, order=order, parent=parent["sha256"],
                    root=source.get("root", parent["sha256"]), boundary=parent["rows"][-1]["model"],
                    steps=list(steps), restart=proof, tokens=800*(steps[-1]-start))
    require(cfg == expected and prefix == source["order"] and parent["rows"][-1]["step"] == start
            and proof == dict(split=start+1, step=start+2, model=proof["model"])
            and min(run[k] for k in ("restore_s", "boundary_s", "setup_s", "split_s", "save_s", "peak")) > 0
            and 0 < run["elapsed"] <= 3600, "Broken continuation")
    identities = [run["sha256"], proof["model"], *(row["model"] for row in run["rows"])]
    require(all(len(x) == 64 and len(bytes.fromhex(x)) == 32 for x in identities), "Invalid identity")
    last = None
    for row, step, expected in zip(run["rows"], steps, overlaps, strict=True):
        v = row["interval"]
        require(row["step"] == step and len(v) == len(cfg["metrics"])
                and all(isfinite(x) and x >= 0 for x in v)
                and all(abs(x-y) < 1e-6 for x, y in zip(v[3:8], expected, strict=True))
                and row["train_s"] > (last["train_s"] if last else 0)
                and row["elapsed"] > (last["elapsed"] if last else 0)
                and row["probe_s"] > 0 and row["train_s"]+row["probe_s"] <= row["elapsed"] <= run["elapsed"]
                and set(row["scores"]) == set(dimensions), "Mismatched interval")
        for split, dim in dimensions.items():
            check_panel(row["scores"][split], dim, last and last["scores"][split])
        last = row
    counts = run["retention"]
    require(len(counts) == 48 and all(type(x) is int and 0 <= x <= 12 for x in counts)
            and sum(counts) == last["scores"]["validation"]["cells"]["omitted"]["change"]["retained"],
            "Invalid retention")


def audit_block(parent, runs, start):
    data = tables()
    dimensions = census(data, "BA")
    plans = {seed: replay(data, seed, start) for seed in SEEDS}
    require(len(parent) == 24 and len(runs) in range(6, 25, 6), "Need paired rotations")
    counts = {}
    for (seed, cell), p, run in zip(schedule(8)[:len(runs)], parent[:len(runs)], runs, strict=True):
        require(p["design"]["seed"] == seed and p["design"]["cell"] == cell, "Reordered cohort")
        check(run, p, start, plans[seed], dimensions)
        counts[seed, cell] = run["retention"]
    if len(runs) != 24:
        return {}
    return {arch+"both minus "+signal: compare(
        [counts[s, arch+"both"] for s in SEEDS], [counts[s, arch+signal] for s in SEEDS])
        for arch in ("packet_", "sequence_") for signal in ("answer", "trace", "shift")}


def load(path):
    return list(map(json.loads, path.read_bytes().splitlines()))


def sealed(directory, cell):
    """Reconcile the independent readback and archive receipts with the live reduction."""
    d = directory/cell
    run = summarize(directory, cell)
    checked = json.loads((d/"aggregate.checked").read_bytes())
    require(checked == {k: v for k, v in run.items() if k != "retention"}, "Readback changed")
    receipt = (d/"ready").read_bytes()
    pin, size = receipt.decode("ascii").split()
    require((d/"archive.ok").read_bytes() == receipt and pin == run["sha256"]
            and 365000000 < int(size) <= 400000000, "Unconfirmed archive")
    return run


def collect(directory, rotations, parent, start, output, prefix=None):
    require(rotations in (2, 4, 6, 8), "Need complete architecture pairs")
    runs = [sealed(directory/str(seed), cell) for seed, cell in schedule(rotations)]
    audit_block(parent, runs, start)
    lines = [json.dumps(r, allow_nan=False, separators=(",", ":"))+"\n" for r in runs]
    if prefix is not None:
        require(rotations > 2 and "".join(lines[:-6]).encode() == prefix.read_bytes(),
                "A previous rotation changed")
    with output.open("x", encoding="ascii") as stream:
        stream.writelines(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("anchor", type=Path)
    parser.add_argument("blocks", type=Path, nargs="+")
    parser.add_argument("--source", type=Path, help="Collect the last block from verified seed directories")
    parser.add_argument("--rotations", type=int, choices=(2, 4, 6, 8))
    parser.add_argument("--prefix", type=Path, help="Require byte identity with the preceding paired prefix")
    args = parser.parse_args()
    require((args.source is None) == (args.rotations is None)
            and (args.prefix is None or args.source is not None), "Missing source or rotation count")
    require(file_sha256(args.anchor) == REFERENCE and len(args.blocks) <= len(BLOCKS), "Unknown reference")
    parent = load(args.anchor)
    audit(parent, "BA", 8)
    for start, path in zip(BLOCKS, args.blocks):
        if args.source is not None and path == args.blocks[-1]:
            collect(args.source, args.rotations, parent, start, path, args.prefix)
        runs = load(path)
        contrasts = audit_block(parent, runs, start)
        print(file_sha256(path), BLOCKS[start][-1])
        for run in runs:
            cfg = run["design"]
            print(cfg["seed"], cfg["cell"], controls_pass(run), sum(run["retention"]),
                  round(run["elapsed"], 2))
        print(contrasts)
        parent = runs


if __name__ == "__main__":
    main()
