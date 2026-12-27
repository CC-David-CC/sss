"""Track individual field conflicts through a dip and two subsequent readings."""

import argparse
import json
from pathlib import Path

from .reader_substeps_field_pairs import PANELS, cell, intersect, read_pair
from .reader_substeps import CONFLICTS, require
from .reader_substeps_long import ROOT, SEEDS, load, table

STEPS = (39936, 43008, 46080, 49152)


def histogram(rows, n):
    require(len(rows) == 4, "Expected four readings")
    for i in (0, 2):
        intersect(rows[i], rows[i+1], n)
    counts = [0]*16
    for a, b, c, d in zip(*rows, strict=True):
        counts[8*a+4*b+2*c+d] += 1
    return counts


def reconcile(counts, cells, n):
    require(len(counts) == 16 and all(type(k) is int and k >= 0 for k in counts)
            and sum(counts) == n, "Bad histogram")
    require(len(cells) == 4, "Wrong panel length")
    prior = 0
    for flag, record in zip((8, 4, 2, 1), cells, strict=True):
        total = sum(k for i, k in enumerate(counts) if i & flag)
        require(record["membership"] == {"n": n, "strict": total}, "Wrong marginal")
        if flag < 8:
            kept = sum(k for i, k in enumerate(counts) if i & flag and i & (2*flag))
            require(record["change"] == dict(retained=kept, gained=total-kept, lost=prior-kept),
                    "Wrong consecutive overlap")
        prior = total
    return sum(counts[8:12]), counts[11], counts[10], counts[9], counts[8], counts[15]


def reduce(runs, sources):
    require(len(sources) == 4, "Expected four directories")
    result = {}
    for seed in SEEDS:
        records = runs[seed][-4:]
        folders = [base/str(seed)/"packet_route" for base in sources]
        left = read_pair(*folders[:2], records[1])
        right = read_pair(*folders[2:], records[3])
        result[str(seed)] = dict(pins=[b["sha256"] for b in records],
                                 counts={p: histogram(left[p]+right[p], CONFLICTS[p]) for p in PANELS})
    return result


def report(runs, data):
    require(set(data) == set(map(str, SEEDS)), "Incomplete cohort")
    rows = []
    for seed in SEEDS:
        record = data[str(seed)]
        blocks = runs[seed][-4:]
        require(tuple(b["rows"][0]["step"] for b in blocks) == STEPS and set(record) == {"pins", "counts"}
                and record["pins"] == [b["sha256"] for b in blocks] and set(record["counts"]) == set(PANELS),
                "Different endpoints")
        for p in PANELS:
            cells = [cell(b["rows"][0]["scores"], p) for b in blocks]
            rows.append((seed, p, *reconcile(record["counts"][p], cells, CONFLICTS[p])))
    return table("Seed|Panel|Lost at 43008|1011|1010|1001|1000|1111", rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sources", type=Path, nargs=4)
    args = parser.parse_args()
    runs = load(STEPS[-1])
    if args.sources:
        records = reduce(runs, args.sources)
        report(runs, records)
        print(json.dumps(records, separators=(",", ":")))
    else:
        print(report(runs, json.loads((ROOT/"p4-recovery-49152.json").read_bytes())))
