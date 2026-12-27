"""Pair all 15 final readers in registration order without exporting question flags."""

import argparse
import json
from pathlib import Path

from sss.records import file_sha256
from sss.suites.ascii_school.reader_substeps_order import SEEDS, grid
from .reader_substeps import require
from .reader_substeps_compare import read
from .reader_substeps_order_pairs import anchor, reduce_pair, rows


def historical(cell):
    init, stream, phase = cell
    return init == stream and phase == 0


def manifest(runs, references):
    """Create an ordered set of small public bindings from checked histories."""
    require(tuple(runs) == grid() and set(references) == set(SEEDS), "Incomplete history")
    result = []
    for cell, blocks in runs.items():
        require(len(blocks) == 2, "Both composition boundaries required")
        ref = references[cell[0]] if historical(cell) else None
        item = anchor(cell, *blocks, reference=ref)
        if ref is not None:
            item["replay"] = ref["file_sha256"]
        result.append(item)
    require(len({a["checkpoint"] for a in result}) == len(result), "Repeated checkpoint")
    return result


def extract(item, source):
    """Accept a historical replay file or the measured final folder for a new run."""
    if historical(item["cell"]):
        require(file_sha256(source) == item["replay"], "Replay changed")
        obj = json.loads(source.read_bytes())
        require(obj["checkpoint"] == item["checkpoint"], "Wrong historical checkpoint")
        return obj["hits"]
    run = read(source)
    require(run["sha256"] == item["checkpoint"] and run["design"]["block"] == item["cell"]+[49152]
            and run["rows"][-1]["step"] == 49152, "Wrong final reader")
    return run["rows"][-1]["originals"]


def observations(items, sources):
    """Verify the bindings before calculating the ten within-parent contrasts."""
    require([x["cell"] for x in items] == list(map(list, grid())) and len(sources) == len(items),
            "Incomplete or reordered manifest")
    bound = {cell: (a, extract(a, p)) for cell, a, p in zip(grid(), items, sources, strict=True)}
    records = []
    for cell, (right, new) in bound.items():
        if cell[2]:
            left, old = bound[cell[:2]+(0,)]
            records.append(reduce_pair(cell, left, right, old, new))
    return records


def check(runs, references, records):
    """Validate each public margin and keep all panels and omitted programs separate."""
    require(type(records) is list and len(records) == sum(int(bool(c[2])) for c in grid()),
            "Wrong number of records")
    bindings = dict(zip(grid(), manifest(runs, references), strict=True))
    out = []
    for cell, record in zip((c for c in grid() if c[2]), records, strict=True):
        zero = cell[:2]+(0,)
        scores = [runs[c][-1]["rows"][-1]["scores"] for c in (zero, cell)]
        out.extend(rows(cell, bindings[zero], bindings[cell], scores, record))
    return out


def write(path, value):
    with path.open("x", encoding="utf-8") as out:
        print(json.dumps(value, separators=(",", ":"), allow_nan=False), file=out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("bind", "reduce", "check"))
    parser.add_argument("path", type=Path)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--sources", nargs=len(grid()), type=Path)
    args = parser.parse_args()
    if args.mode == "reduce":
        if not args.manifest or not args.sources:
            parser.error("Private reduction requires --manifest and --sources")
        write(args.path, observations(json.loads(args.manifest.read_bytes()), args.sources))
    else:
        from .reader_substeps_field_summary import table
        from .reader_substeps_order_grid import ROOT, histories

        cohort = histories(49152)[0]
        refs = {s: json.loads((ROOT/f"order-reference-{s}.json").read_bytes()) for s in SEEDS}
        if args.manifest or args.sources:
            parser.error("Only reduce accepts private inputs")
        if args.mode == "check":
            print(table("Init|Stream|Phase|Panel|Orders|Base|Shift|Delta|Both|New|Lost|Neither|"
                        "Up|Tied|Down|SD", check(cohort, refs, json.loads(args.path.read_bytes()))))
        else:
            write(args.path, manifest(cohort, refs))
