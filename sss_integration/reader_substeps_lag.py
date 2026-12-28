"""Run a registered follow-up from one of the three staged packet histories."""

import argparse
import os
from pathlib import Path

import torch

from sss.suites.ascii_school.reader_substeps_lag import AT_BASE, BLOCKS, lineage, plan
from .reader_ba_long import require
from .reader_substeps_compare import _run_plan, read_report
from .structured_smoke import clock


def run(folder, seed, end, sink, device, incoming, *, mini=False):
    return _execute(folder, seed, end, sink, device, incoming, mini, plan, lineage)


def _execute(folder, seed, end, sink, device, incoming, mini, build, ancestry):
    begin = clock(device)
    parent, pin, _, _ = incoming
    order = build(seed, end)
    if mini:
        require(device == "cpu" and parent["design"]["mini"] is True, "Expected CPU fixture")
        order = order[:2]+order[12288:12290]+order[24576:24576+4*(end//12288-2)]
        chain = parent["design"].get("lag_parents", [])+[pin]
    else:
        chain = ancestry(seed, end, parent, pin)
    return _run_plan(folder, seed, "packet", "staged", end, sink, device, incoming,
                     mini, True, begin, order, lag_parents=chain)


def main():
    _cli(BLOCKS, run)


def _cli(blocks, execute):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("seed", type=int, choices=tuple(AT_BASE))
    p.add_argument("end", type=int, choices=blocks)
    p.add_argument("--source-fd", type=int, required=True)
    p.add_argument("--checkpoint-fd", type=int, required=True)
    p.add_argument("--parent", type=Path, required=True)
    p.add_argument("--receipt", type=Path, required=True)
    p.add_argument("--pin", required=True)
    a = p.parse_args()
    require(not a.folder.exists() and min(a.source_fd, a.checkpoint_fd) >= 3
            and a.source_fd != a.checkpoint_fd and torch.cuda.device_count() == 1,
            "Need a new folder, separate streams and one device")
    pin, size, _ = a.receipt.read_text().split()
    require(a.pin == pin and 365000000 < int(size) < 400000000, "Wrong receipt")
    parent = read_report(a.parent)
    torch.use_deterministic_algorithms(True)
    torch.cuda.set_per_process_memory_fraction(.0081)
    with os.fdopen(a.source_fd, "rb") as source, os.fdopen(a.checkpoint_fd, "wb") as sink:
        execute(a.folder, a.seed, a.end, sink, "cuda", (parent, pin, int(size), source))


if __name__ == "__main__":
    main()
