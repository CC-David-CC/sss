"""Price the shared native prefix once, from the first continuation through archive."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from sss.records import digest
from .reader_substeps_field_switch import ROOT, SEEDS, field_history, require, table
from .reader_substeps_p4 import load as single_history


def prefix():
    single = single_history()
    fields = field_history(49152)
    return {s: single[s]+fields[s] for s in SEEDS}


def timestamp(line):
    dt = datetime.strptime(line, "%a %b %d %I:%M:%S %p UTC %Y")
    return int(dt.replace(tzinfo=timezone.utc).timestamp())


def measure(base, seed, run):
    name = f"{seed}-packet_route"
    path = base/str(seed)/"packet_route"
    if seed == 7612 and run["rows"][-1]["step"] == 12288:
        name += "-r1"
    log = (base/f"{name}.log").read_text().splitlines()
    start = timestamp(log[0])
    transfer = (base/f"{name}.transfer").read_text().splitlines()
    receipt = path/"archive.ok"
    require(receipt.read_bytes() == (path/"ready").read_bytes()
            and receipt.read_text().split() == [run["sha256"], str(run["archive"]["size"])]
            and transfer[-1] == f'Archive acknowledged {seed}/packet_route {run["sha256"]}'
            and digest(json.loads((path/"aggregate.checked").read_bytes())) == run["archive"]["aggregate"],
            "Wrong timing source")
    ready, checked, ack = (int(p.stat().st_mtime) for p in
                           (path/"ready", path/"aggregate.checked", receipt))
    require(start <= timestamp(log[-1]) <= checked and start <= ready <= checked <= ack,
            "Inconsistent event order")
    return [start, ready, checked, ack]


def reduce(blocks, sources):
    records = []
    for base, group in zip(sources, zip(*(blocks[s] for s in SEEDS), strict=True), strict=True):
        times = [measure(base, s, run) for s, run in zip(SEEDS, group, strict=True)]
        if not records:
            origin = min(t[0] for t in times)
        records.append(dict(step=group[0]["rows"][-1]["step"], pins=[r["sha256"] for r in group],
                            times=[[t-origin for t in line] for line in times]))
    return records


def summary(blocks, records):
    """Elapsed campaign time uses the outer endpoints, including gaps and failed attempts."""
    result, stages = [], []
    previous = 0
    ends = {6144, 12288, *range(15360, 49153, 3072)}
    require([r["step"] for r in records] == sorted(ends), "Missing boundary")
    for record, group in zip(records, zip(*(blocks[s] for s in SEEDS), strict=True), strict=True):
        require(set(record) == {"pins", "step", "times"}
                and record["pins"] == [r["sha256"] for r in group], "Wrong archive")
        timing = record["times"]
        for seed, run, row in zip(SEEDS, group, timing, strict=True):
            start, ready, checked, ack = row
            require(run["design"]["seed"] == seed and record["step"] == run["rows"][-1]["step"]
                    and all(type(v) is int for v in row) and previous <= start <= ready <= checked <= ack
                    and ready-start+1 >= run["elapsed"] and ack-checked+2 >= run["archive"]["seconds"],
                    "Impossible clock")
        first = min(t[0] for t in timing)
        end = max(t[-1] for t in timing)
        require(previous or first == 0, "Missing origin")
        result.append((record["step"], first-previous, *(d-a for a, b, c, d in timing),
                       end-first, end))
        previous = end
    for lower, upper in ((2304, 12288), (12288, 24576), (24576, 49152)):
        for seed in SEEDS:
            part = [b for b in blocks[seed] if lower < b["rows"][-1]["step"] <= upper]
            train = sum(b["rows"][-1]["train_s"] for b in part)
            probe = sum(b["boundary_s"]+sum(r["probe_s"] for r in b["rows"]) for b in part)
            elapsed = sum(b["elapsed"] for b in part)
            archive = sum(b["archive"]["seconds"] for b in part)
            require(sum(b["design"]["tokens"] for b in part) == (upper-lower)*800
                    and 0 < train+probe < elapsed, "Wrong prefix cost")
            stages.append((lower, upper, seed, (upper-lower)*800, f"{train:.2f}",
                           f"{probe:.2f}", f"{elapsed:.2f}", archive))
    spans = {r[0]: r[-1] for r in result}
    hits = {}
    for step in (24576, 49152):
        counts = []
        for seed in SEEDS:
            block, = [b for b in blocks[seed] if b["rows"][-1]["step"] == step]
            counts.append(block["rows"][-1]["scores"]["fresh"]["selection"]["conflict"]["change"]["retained"])
        hits[step] = counts
    rates = []
    for lo, hi in ((12288, 24576), (12288, 49152), (24576, 49152)):
        seconds = spans[hi]-spans[lo]
        net = [a-b for a, b in zip(hits[hi], hits.get(lo, [0]*3), strict=True)]
        rates.append((lo, hi, seconds, *net, sum(net), f"{sum(net)/seconds:.5f}"))
    return dict(waves=table("End|Gap|7612|7613|7614|Wave|Cumulative", result),
                cost=table("Start|End|Seed|Positions|Train|Probes|Run|Archive", stages),
                rates=table("Start|End|Seconds|7612|7613|7614|Total|Groups/s", rates))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--sources", type=Path, nargs="+")
    args = p.parse_args()
    blocks = prefix()
    if args.sources:
        records = reduce(blocks, args.sources)
        summary(blocks, records)
        print(json.dumps(records, separators=(",", ":")))
    else:
        records = json.loads((ROOT/"p4-prefix-clock.json").read_bytes())
        print("\n\n".join(summary(blocks, records).values()))
