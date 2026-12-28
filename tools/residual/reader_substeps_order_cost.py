"""Charge confirmed practice-order runs once, including the shared prefixes."""

import argparse
import json
import math
from pathlib import Path
import re

from sss.suites.ascii_school.reader_substeps_order import blocks, parent
from .reader_substeps import require
from .reader_substeps_field_summary import table
from .reader_substeps_fields import ROOT
from .reader_substeps_phase import verify
from .reader_substeps_throughput import timestamp


def name(block):
    return "order-" + "-".join(map(str, block))


def _registered(block, continuation):
    if continuation:
        from sss.suites.ascii_school.reader_substeps_order_retention import blocks as extensions

        return block in extensions()
    return block in blocks()


def capture(text, block, *, continuation=False):
    """Discard private paths, absolute timestamps and host information."""
    marks = re.findall(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{9}Z$", text, re.M)
    entries = re.findall(r"^Verified (\S+) ([a-f0-9]{64}) (\d+) (\d+(?:\.\d+)?)(?= |$)", text, re.M)
    require(_registered(block, continuation) and len(marks) == 2 and len(entries) == 1
            and len(re.findall(r"^Verified ", text, re.M)) == 1
            and entries[0][0] == name(block), "Expected one timed order receipt")
    start, end = map(timestamp, marks)
    require(start < end, "Reversed clock")
    _, pin, size, seconds = entries[0]
    return dict(block=list(block), checkpoint=pin, bytes=int(size), wall_ns=end-start, relay_s=float(seconds))


def cost(run, clock, *, continuation=False):
    cfg, saved = run["design"], run["archive"]
    require(set(clock) == {"block", "checkpoint", "bytes", "wall_ns", "relay_s"}
            and clock["block"] == cfg["block"] and _registered(tuple(clock["block"]), continuation)
            and clock["checkpoint"] == saved["sha256"] == run["sha256"]
            and clock["relay_s"] == saved["seconds"]
            and clock["bytes"] == saved["size"] and type(clock["wall_ns"]) is int,
            "Different clock or archive")
    wall = clock["wall_ns"]/1e9
    last = run["rows"][-1]
    trained = last["train_s"]
    probes = sum(row["probe_s"] for row in run["rows"])
    replay = last.get("pair_s", 0)
    other = sum(run[k] for k in ("setup_s", "restore_s", "boundary_s", "split_s"))
    # The receiver reads the stream during serialization. Never add the two durations.
    require(all(math.isfinite(x) and x > 0 for x in
                (trained, probes, other, run["elapsed"], run["save_s"], saved["seconds"]))
            and 0 <= replay and trained+probes+replay+other+run["save_s"] <= run["elapsed"] <= wall
            and saved["seconds"] <= wall, "Impossible time")
    return (*cfg["block"], *(f"{v:.3f}" for v in
            (trained, probes, replay, other, run["save_s"], saved["seconds"], run["elapsed"], wall)),
            f"{8*12288/wall:.2f}")


def audit(clocks):
    """Allow only complete chronological cohorts. Reuse each verified parent."""
    expected = blocks()[:len(clocks)]
    require(len(clocks) in (2, 4, 16, 28)
            and [list(b) for b in expected] == [c["block"] for c in clocks]
            and len({c["checkpoint"] for c in clocks}) == len(clocks), "Incomplete or repeated cohort")

    def read(stem):
        return json.loads((ROOT / (stem+".json")).read_bytes())

    runs, rows = {}, []
    for block, clock in zip(expected, clocks, strict=True):
        prior = parent(*block)
        if isinstance(prior, str):
            before = read(f"fields-{block[0]}-packet-staged")
        else:
            before = runs[prior] if prior else None
        run = verify(read(name(block)), before, read(f"order-reference-{block[1]}"))
        rows.append(cost(run, clock))
        runs[block] = run
    return runs, table("Init|Stream|Phase|End|Train|Assess|Pair|Setup and checks|Save|Relay|Run|Wall|Examples/s", rows)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("clocks", type=Path)
    cli.add_argument("--logs", nargs="+", type=Path)
    a = cli.parse_args()
    if a.logs:
        records = [capture(p.read_text(), b) for p, b in
                   zip(a.logs, blocks()[:len(a.logs)], strict=True)]
        _, report = audit(records)
        with a.clocks.open("x") as f:
            print(json.dumps(records, separators=(",", ":")), file=f)
    else:
        _, report = audit(json.loads(a.clocks.read_bytes()))
    print(report)
