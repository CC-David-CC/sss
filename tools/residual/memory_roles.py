"""Audit the position of each read in the actual practice stream and developer panels."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import struct
import sys

from sss.records import digest, file_sha256
from sss.suites.episodic_memory.algebra import MODES, catalog
from sss.suites.episodic_memory.game import lessons
from sss.suites.episodic_memory.lexicon import IDS, LABEL, LEX, WIDTH, units
from sss.suites.episodic_memory.worlds import SCHEMAS, VERSION, world
from .prepare_memory import SCALES

ROW = struct.Struct(f"<{WIDTH}H")
CALL, EXECUTE, ANSWER = (LABEL+IDS[x] for x in ("<call>", "<execute>", "<answer>"))


def operators(mode):
    """Collapse arguments, never supply a query or expected action to a learner."""
    table = {}
    for schema in range(len(SCHEMAS)):
        for text, action in catalog(schema)[1][mode].items():
            key = tuple(LABEL+t for t in units(text))
            if table.setdefault(key, action.op) != action.op:
                raise ValueError("Ambiguous operator")
    return table


def signature(row, table):
    stop = row.index(ANSWER)
    calls = []
    i = 0
    while CALL in row[i:stop]:
        start = row.index(CALL, i, stop)
        end = row.index(EXECUTE, start+1, stop)
        op = table.get(tuple(row[start+1:end]))
        if op is None:
            raise ValueError("Unknown operation")
        calls.append(op)
        i = end + 1
    if len(calls) != row.count(CALL) or len(calls) != row.count(EXECUTE):
        raise ValueError("Unpaired operation")
    return tuple(calls)


def shard(path, mode, start, stop, table):
    r = json.loads((path/"receipt.json").read_bytes())
    if (r["version"], r["seed"], r["start"], r["stop"], r["width"], r["lex"]) != (
            VERSION, 1701, start, stop, WIDTH, digest(LEX)):
        raise ValueError("Unexpected stream")
    source = path/mode
    if (source.stat().st_size != (stop-start)*ROW.size or
            file_sha256(source) != r["modes"][mode]["sha256"]):
        raise ValueError("Stream changed")
    counts = Counter()
    with source.open("rb") as f:
        for block in iter(lambda: f.read(1024*ROW.size), b""):
            counts.update(signature(row, table) for row in ROW.iter_unpack(block))
    if sum(counts.values()) != stop-start:
        raise ValueError("Missing rows")
    return counts


def panel(name):
    return Counter(tuple(a.op for a, _ in t.steps)
                   for i in range(8) for t in lessons(world(name, i)))


def report(data, mode, through):
    table = operators(mode)
    counts = Counter()
    for start, stop in zip((0, *SCALES), SCALES):
        counts.update(shard(data/str(stop), mode, start, stop, table))
        if stop == through:
            break
    else:
        raise ValueError("Unknown milestone")
    return {"practice": counts, "atomic": panel("atomic"), "composition": panel("composition")}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("--mode", choices=MODES, required=True)
    p.add_argument("--through", type=int, choices=SCALES, required=True)
    args = p.parse_args()
    groups = report(args.data, args.mode, args.through)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["ordered_operations", *groups])
    for key in sorted(set().union(*groups.values())):
        writer.writerow([" then ".join(key) or "none", *(c[key] for c in groups.values())])


if __name__ == "__main__":
    main()
