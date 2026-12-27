"""Recover paired retention at 36,864 and 49,152 total updates within one reader type."""

import argparse
import json
from pathlib import Path

from sss.records import digest
from .reader_substeps import aggregates, require
from .reader_substeps_compare import read
from .reader_substeps_curricula import ARCHES, CONTROLS, SEEDS, cohort, compare, table
from .reader_substeps_fields import ROOT
from .reader_substeps_native_pairs import comparison, extract
from .reader_substeps_stalls import triggers
from .reader_substeps_trajectories import retained


def reduce_pair(arch, control, sources):
    """Keep counts and pins only. Require the original three consecutive recordings per arm."""
    require(arch in ARCHES and control in CONTROLS and set(sources) == set(map(str, SEEDS)), "Wrong cohort")
    result = {}
    for seed in SEEDS:
        paths = sources[str(seed)]
        require(set(paths) == {"staged", control}, "Wrong schedules")
        arms = []
        for name in ("staged", control):
            require(len(paths[name]) == 3, "Three saved boundaries required")
            blocks = [read(Path(p)) for p in paths[name]]
            for block in blocks:
                cfg = block["design"]
                require((cfg["seed"], cfg["arch"], cfg["schedule"]) == (seed, arch, name), "Wrong source")
            arms.append(blocks)
        counts = extract(*arms)
        counts["endpoints"] = [endpoint_digests(blocks) for blocks in arms]
        result[str(seed)] = counts
    return dict(arch=arch, control=control, seeds=result)


def endpoint_digests(blocks):
    """Rebuild native counts and adjacent changes after extracting private intersections."""
    previous, pins = {}, []
    for i, block in enumerate(blocks):
        row = block["rows"][-1]
        cells = {p: score["native"]["cells"] for p, score in row["scores"].items()}
        aggregates(cells, previous)
        if i:
            pins.append(digest(dict(step=row["step"], model=row["model"], cells=cells)))
    return pins


def point_pair(history, schedule):
    """The last two multiples of 12,288 composition updates need not be adjacent saves."""
    require(schedule in ("staged", *CONTROLS), "Wrong schedule")
    steps = (24576, 49152) if schedule == "interleaved" else (36864, 49152)
    rows = [b["rows"][-1] for b in history if b["rows"][-1]["step"] in steps]
    require(tuple(row["step"] for row in rows) == steps, "Missing acquisition reading")
    points = [tuple(row["scores"][p]["native"]["cells"]["familiar"]["stages"][-1]["exact"]
                    for p in ("practice", "fresh")) for row in rows]
    return steps[0], *points[0], *points[1], *triggers(points)


def report(arch, control, staged, other, record):
    require(set(record) == {"arch", "control", "seeds"} and (record["arch"], record["control"]) ==
            (arch, control) and set(record["seeds"]) == set(map(str, SEEDS)), "Wrong comparison")
    tables = compare(staged, other, arch, control, 49152, "total")
    overlap, gates, rates = [], [], []
    differences = {}
    for seed in SEEDS:
        arms = staged[seed][1:], other[seed][1:]
        data = record["seeds"][str(seed)]
        require(set(data) == {"pins", "counts", "endpoints"} and
                data["endpoints"] == [endpoint_digests(arm) for arm in arms], "Native endpoints changed")
        rows = comparison(*arms, {k: data[k] for k in ("pins", "counts")})
        overlap.extend(rows)
        for row in rows:
            differences.setdefault(row[1:3], []).append(row[4]-row[5])
        for name, history, side in (("staged", staged[seed], "left"), (control, other[seed], "right")):
            final = history[-1]["rows"][-1]["scores"]
            gates.append((seed, name, *point_pair(history, name),
                          *(retained(final, family) for family in ("familiar", "omitted"))))
            elapsed = sum(b["elapsed"] for b in history)
            for family in ("familiar", "omitted"):
                counts = data["counts"]["fresh"][family]
                kept = counts["shared"]+counts[side]
                new = counts[side+"_new"]
                rates.append((seed, name, family, kept, new, f"{elapsed:.2f}",
                              f"{kept/elapsed:.6f}", f"{new/elapsed:.6f}"))
    tables["overlap"] = table("Seed|Panel|Family|Both|Staged only|Control only|Neither|Staged new|Control new|"
                              "Staged wins|Ties|Control wins|SD", overlap)
    tables["ranges"] = table("Panel|Family|7612|7613|7614|Min|Max|Consistent sign favors", [
        (*key, *ds, min(ds), max(ds), "staged" if min(ds) > 0 else control if max(ds) < 0 else "unresolved")
        for key, ds in differences.items()])
    tables["gates"] = table("Seed|Schedule|First step|Practice 1|Fresh 1|Practice 2|Fresh 2|Stall|Acquired|"
                           "Familiar gate|BA gate", gates)
    tables["rates"] = table("Seed|Schedule|Family|Kept|New retained|Run s|Kept/s|New retained/s", rates)
    return tables


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("arch", choices=ARCHES)
    parser.add_argument("control", choices=CONTROLS)
    parser.add_argument("--paths", type=Path, help="Private map of seed to schedule to three directories")
    args = parser.parse_args()
    if args.paths:
        result = reduce_pair(args.arch, args.control, json.loads(args.paths.read_bytes()))
        print(json.dumps(result, separators=(",", ":"), allow_nan=False))
    else:
        path = ROOT/f"schedule-pairs-{args.arch}-{args.control}.json"
        tables = report(args.arch, args.control, cohort(args.arch, "staged"), cohort(args.arch, args.control),
                        json.loads(path.read_bytes()))
        print("\n\n".join(tables.values()))
