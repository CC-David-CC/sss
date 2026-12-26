"""Check a full BA block before releasing any later rotation. Never launch a job."""

import argparse
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_address import SEEDS, tables
from sss.suites.ascii_school.reader_ba_long import BLOCKS, REFERENCE, indices, schedule
from tools.residual.reader_ba_long import audit_block, load, replay, sealed
from tools.residual.reader_ordered import audit
from .reader_ba_long import require, source


def assignment(start):
    """Independently replay both sides of the partial-epoch boundary."""
    probes = BLOCKS[start]
    data = tables()
    plans = {}
    for seed in SEEDS:
        prefix, final, _ = replay(data, seed, start)
        order = indices(seed, probes[-1])
        require(len(order) == probes[-1]*8 and order[:start*8] == indices(seed, start)
                and prefix == digest(order[:start*8]) and final == digest(order),
                "Order discontinuity")
        plans[seed] = dict(prefix=prefix, order=final, probes=list(probes),
                           next_two=digest(order[start*8:(start+2)*8]))
    return {(s, c): plans[s] for s, c in schedule()}


def inspect(directory, anchor, blocks, *, preview=False):
    require(file_sha256(anchor) == REFERENCE and 0 < len(blocks) < len(BLOCKS), "Unknown lineage")
    roots = parents = load(anchor)
    audit(roots, "BA", 8)
    for i, path in enumerate(blocks):
        start = list(BLOCKS)[i]
        current = load(path)
        require(len(current) == 24 or preview and i == len(blocks)-1, "Incomplete prior cohort")
        audit_block(parents, current, start)
        parents = current
    start = list(BLOCKS)[len(blocks)]
    plans = assignment(start)
    require(len(plans) == len(roots) == 24, "Missing assignments")
    result = []
    for index, ((seed, cell), plan) in enumerate(plans.items()):
        root = roots[index]
        require((root["design"]["seed"], root["design"]["cell"]) == (seed, cell), "Moved cell")
        pin = None
        if index < len(parents):
            parent = parents[index]
            folder = directory/str(seed)
            require(sealed(folder, cell) == parent, "Different sealed parent")
            pin = parent["sha256"]
            raw = source(folder/cell, pin, start, root)
            require(raw["design"]["order"] == plan["prefix"]
                    and raw["rows"][-1]["model"] == parent["rows"][-1]["model"], "Bad boundary")
        result.append(dict(seed=seed, cell=cell, parent=pin, **plan))
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("directory", type=Path)
    p.add_argument("anchor", type=Path)
    p.add_argument("blocks", nargs="+", type=Path)
    p.add_argument("--preview", action="store_true", help="Check assignments and only the available paired prefix")
    a = p.parse_args()
    rows = inspect(a.directory, a.anchor, a.blocks, preview=a.preview)
    for row in rows:
        print(row["seed"], row["cell"], row["parent"] or "pending", row["next_two"])
    n = sum(r["parent"] is not None for r in rows)
    print("preview" if a.preview else "complete", n, "of", len(rows), rows[0]["probes"], digest(rows))


if __name__ == "__main__":
    main()
