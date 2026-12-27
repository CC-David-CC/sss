"""Reduce paired private V histories to public intersections and table counts."""

import argparse
import json
from pathlib import Path
from statistics import stdev

from sss.records import digest
from sss.suites.ascii_school.reader_address import SEEDS
from .reader_substeps import SIZES, STEPS, reduce, require


def retained(start, left, right):
    require(len(start) == len(left) == len(right) > 0 and
            all(type(x) is int and x in (0, 1) for row in (start, left, right) for x in row),
            "Invalid memberships")
    kept = [a*b for a, b in zip(left, right, strict=True)]
    return kept, sum((1-a)*b for a, b in zip(start, kept, strict=True))


def compare(packet, sequence):
    """Every consecutive set of 24 groups is one table, two operations, twelve keys."""
    a, p_new = retained(*packet)
    b, s_new = retained(*sequence)
    require(len(a) == len(b) and len(a) % 24 == 0 and len(a) >= 48, "Unmatched tables")
    overlap = sum(x*y for x, y in zip(a, b, strict=True))
    delta = [sum(a[i:i+24])-sum(b[i:i+24]) for i in range(0, len(a), 24)]
    return dict(both=overlap, packet_only=sum(a)-overlap, sequence_only=sum(b)-overlap,
                neither=len(a)-sum(a)-sum(b)+overlap, packet_new=p_new, sequence_new=s_new,
                packet_ahead=sum(x > 0 for x in delta), tied=sum(x == 0 for x in delta),
                sequence_ahead=sum(x < 0 for x in delta), table_sd=stdev(delta))


def pair(root, seed):
    runs, private = {}, {}
    for arch in ("packet", "sequence"):
        name = f"{seed}-{arch}-staged"
        folder = root/"results"/name
        flags = {}
        run = reduce(folder, root/f"{name}.archive", value_groups=flags)
        cfg = run["design"]
        require(cfg["seed"] == seed and cfg["arch"] == arch, "Wrong reader")
        runs[arch] = run
        private[arch] = {}
        for split, n in SIZES.items():
            rows = tuple(flags[step][split] for step in (STEPS[0], *STEPS[-2:]))
            require(all(len(row) == n for row in rows), "Missing requests")
            private[arch][split] = rows
    a, b = (r["design"] for r in runs.values())
    require(all(a[k] == b[k] for k in ("initial", "order", "panels", "practice", "torch", "steps")),
            "Unpaired exposure")
    return dict(seed=seed, reports={arch: digest(r) for arch, r in runs.items()},
                counts={k: compare(private["packet"][k], private["sequence"][k]) for k in SIZES})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    root = parser.parse_args().root
    print(json.dumps([pair(root, s) for s in SEEDS], allow_nan=False))
