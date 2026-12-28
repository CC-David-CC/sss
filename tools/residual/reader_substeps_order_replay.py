"""Reduce strict four-reading histories without exporting any per-request flags."""

import argparse
from copy import deepcopy
import json
from pathlib import Path

from sss.suites.ascii_school.reader_substeps_order import SEEDS, grid
from sss.suites.ascii_school.reader_substeps_order_retention import BASE, blocks
from .reader_substeps import SIZES, aggregates, require
from .reader_substeps_compare import read
from .reader_substeps_lag_groups import field_masks, native_pin
from .reader_substeps_order_cost import ROOT, name
from .reader_substeps_order_extension import verify
from .reader_substeps_order_grid import histories as original
from .reader_substeps_order_pairs import WIDTHS
from .reader_substeps_order_survival import READINGS, audit, compare
from .reader_substeps_order_turnover import historical, write
from .reader_substeps_phase import pin
from .reader_substeps_trajectories import extended_cohort


def histories(end):
    """Append the complete rotation cohorts, preserving all three historical comparisons."""
    require(end in READINGS[2:], "Wrong continuation milestone")
    runs = original(BASE)[0]
    previous, steps = extended_cohort(end)
    refs = {s: json.loads((ROOT/f"order-reference-{s}.json").read_bytes()) for s in SEEDS}
    for s, history in previous.items():
        cell = (s, s, 0)
        for before, again in zip(runs[cell], history[2:4], strict=True):
            require(native_pin(before) == native_pin(again), "Changed original history")
        runs[cell].extend(history[4:])
    for block in blocks():
        if block[-1] <= end:
            chain = runs[block[:3]]
            obj = json.loads((ROOT/(name(block)+".json")).read_bytes())
            require(obj["design"]["block"] == list(block), "Wrong rotation")
            chain.append(verify(obj, chain[-1], refs[block[1]]))
    require(steps[-1] == end and all([b["rows"][-1]["step"] for b in chain] == list(steps[2:])
                                   for chain in runs.values()), "Missing reading")
    return runs


def bindings(runs):
    require(tuple(runs) == grid(), "Incomplete comparison")
    result = []
    for cell, chain in runs.items():
        require([b["rows"][-1]["step"] for b in chain] == list(READINGS), "Wrong endpoint")
        for b, step in zip(chain, READINGS, strict=True):
            cfg = b["design"]
            if historical(cell):
                require(cfg["seed"] == cell[0] and cfg["schedule"] == "staged", "Wrong control")
            else:
                require(cfg["block"] == [*cell, step], "Wrong continuation")
        result.append(dict(cell=list(cell), native=list(map(native_pin, chain))))
    require(len({v for a in result for v in a["native"]}) == len(grid())*4, "Reused boundary")
    return result


def extract(paths, pins):
    """Recompute all native score aggregates, starting at the field parent."""
    require(len(paths) == 5 and len(pins) == 4 and all(pin(p) for p in pins), "Incomplete path")
    field = read(paths[0])
    previous = None
    masks = {p: {k: [] for k in WIDTHS} for p in SIZES}
    for path, step, expected in zip(paths[1:], READINGS, pins, strict=True):
        block = read(path)
        if previous is None:
            previous = field_masks(field, block)
        row = block["rows"][-1]
        require(row["step"] == step, "Wrong private reading")
        scores = {p: dict(native=row["scores"][p]["native"]) for p in SIZES}
        for p, families in masks.items():
            for k, observations in families.items():
                observations.append(scores[p]["native"]["cells"][k]["groups"])
        compact = deepcopy(scores)
        aggregates(compact, previous)
        row["scores"] = compact
        require(native_pin(block) == expected, "Different private scores or ancestry")
    return masks


def observations(items, folders):
    require(all(set(item) == {"cell", "native"} for item in items)
            and [item["cell"] for item in items] == list(map(list, grid()))
            and len(folders) == len(items), "Incomplete or reordered grid")
    masks = {cell: extract(paths, item["native"])
             for cell, item, paths in zip(grid(), items, folders, strict=True)}
    pairs = []
    for cell, right in masks.items():
        if not cell[2]:
            continue
        left = masks[cell[:2]+(0,)]
        counts = {p: {k: compare(left[p][k], right[p][k], w) for k, w in WIDTHS.items()}
                  for p in SIZES}
        pairs.append(dict(cell=list(cell), counts=counts))
    return dict(bindings=items, pairs=pairs)


def comparisons(runs, record):
    """Check all margins, adjacent intersections and repeated phase-zero histograms."""
    cells = [c for c in grid() if c[2]]
    require(set(record) == {"bindings", "pairs"} and record["bindings"] == bindings(runs)
            and len(record["pairs"]) == len(cells), "Wrong four-reading manifest")
    checked, histograms = {}, {}
    for cell, item in zip(cells, record["pairs"], strict=True):
        require(set(item) == {"cell", "counts"} and item["cell"] == list(cell)
                and set(item["counts"]) == set(SIZES), "Missing or reordered pair")
        base = cell[:2]+(0,)
        for panel, size in SIZES.items():
            counts = item["counts"][panel]
            require(set(counts) == set(WIDTHS), "Wrong program families")
            for family, width in WIDTHS.items():
                pair = counts[family]
                sources = [[b["rows"][-1]["scores"][panel]["native"]["cells"][family]
                            for b in runs[c]] for c in (base, cell)]
                stats = audit(pair, *sources, size//24, width)
                key = base, panel, family
                require(histograms.setdefault(key, pair["base"]) == pair["base"], "Base changed")
                checked[cell, panel, family] = stats
    return checked


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("bind", "reduce", "check"))
    cli.add_argument("path", type=Path)
    cli.add_argument("--manifest", type=Path)
    cli.add_argument("--sources", type=Path, nargs=5, action="append",
                     metavar=("FIELD", "A", "B", "C", "D"))
    args = cli.parse_args()
    if args.mode == "reduce":
        if not args.manifest or not args.sources:
            cli.error("Provide manifest and five run folders per history in grid order")
        write(args.path, observations(json.loads(args.manifest.read_bytes()), args.sources))
    else:
        if args.sources or args.manifest:
            cli.error("Private paths are only for reduction")
        cohort = histories(READINGS[-1])
        if args.mode == "bind":
            write(args.path, bindings(cohort))
        else:
            records = comparisons(cohort, json.loads(args.path.read_bytes()))
            print(len(records), "paired panels verified")
