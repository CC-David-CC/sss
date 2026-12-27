"""Compare the same conflicts retained at two pairs of field checkpoints."""

import argparse
import json
from pathlib import Path

from sss.records import digest
from .reader_compose import turnover
from .reader_substeps import CONFLICTS, aggregates, require
from .reader_substeps_long import ROOT, SEEDS, load, table

EARLY = 24576
PANELS = ("validation", "fresh")
HORIZONS = (36864, 49152)


def intersect(before, after, n):
    require(all(len(row) == n and all(type(x) is int and x in (0, 1) for x in row)
                for row in (before, after)), "Invalid conflict flags")
    return [x*y for x, y in zip(before, after, strict=True)]


def cell(scores, panel):
    return scores[panel]["selection"]["conflict"]


def read_pair(previous, folder, public):
    """Reproduce the sealed aggregate before using a private membership vector."""
    record = json.loads((folder/"run.json").read_bytes())
    row, = record["rows"]
    first, second = record["boundary"], row["scores"]
    start = record["design"]["start"]
    before = json.loads((previous/f"step-{start}.json").read_bytes())
    require(before["step"] == start and before["scores"] == first
            and row == json.loads((folder/f'step-{row["step"]}.json').read_bytes()),
            "Saved flags disagree")
    masks = {p: (cell(first, p)["groups"], cell(second, p)["groups"]) for p in PANELS}
    prior = {}
    for scores in (first, second):
        aggregates(scores, prior)
    require(digest(record) == public["archive"]["aggregate"], "Reading differs from sealed aggregate")
    return masks


def read_mask(previous, folder, public):
    pair = read_pair(previous, folder, public)
    return {p: intersect(*pair[p], CONFLICTS[p]) for p in PANELS}


def endpoints(blocks):
    early, late = blocks[3], blocks[-1]
    require(early["rows"][0]["step"] == EARLY and late["rows"][0]["step"] in HORIZONS,
            "Wrong comparison")
    return early, late


def reduce(runs, early_parent, early_folder, late_parent, late_folder):
    result = {}
    for seed in SEEDS:
        pair = endpoints(runs[seed])
        sub = Path(str(seed))/"packet_route"
        left = read_mask(early_parent/sub, early_folder/sub, pair[0])
        right = read_mask(late_parent/sub, late_folder/sub, pair[1])
        result[str(seed)] = dict(pins=[r["sha256"] for r in pair],
                                 counts={p: turnover(left[p], right[p]) for p in PANELS})
    return result


def reconcile(counts, a, b, n):
    require(set(counts) == {"retained", "lost", "gained"}
            and all(type(x) is int and x >= 0 for x in counts.values()), "Unexpected count")
    both, lost, new = (counts[k] for k in ("retained", "lost", "gained"))
    require(both+lost == a and both+new == b and both+lost+new <= n, "Impossible overlap")
    return both, lost, new, n-both-lost-new, new-lost


def report(runs, records):
    require(set(records) == set(map(str, SEEDS)), "Incomplete cohort")
    rows = []
    for seed in SEEDS:
        pair = endpoints(runs[seed])
        entry = records[str(seed)]
        require(set(entry) == {"pins", "counts"} and entry["pins"] == [r["sha256"] for r in pair]
                and set(entry["counts"]) == set(PANELS), "Different runs or panels")
        for panel in PANELS:
            a, b = [cell(r["rows"][0]["scores"], panel)["change"]["retained"] for r in pair]
            matched = reconcile(entry["counts"][panel], a, b, CONFLICTS[panel])
            rows.append((seed, panel, a, b, *matched))
    return table("Seed|Panel|Early|Late|Both|Lost|Gained|Neither|Net", rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("end", type=int, choices=HORIZONS)
    parser.add_argument("--sources", nargs=4, type=Path, metavar=("A1", "A2", "B1", "B2"))
    args = parser.parse_args()
    histories = load(args.end)
    if args.sources:
        result = reduce(histories, *args.sources)
        report(histories, result)
        print(json.dumps(result, separators=(",", ":"), allow_nan=False))
    else:
        print(report(histories, json.loads((ROOT/f"p4-pairs-{args.end}.json").read_bytes())))
