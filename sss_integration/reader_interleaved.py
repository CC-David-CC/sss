"""Read a verified interleaved parent twice for boundary replay and split rollback."""

import argparse
import os
from pathlib import Path

import torch

from sss.suites.ascii_school.reader_interleaved import BLOCK, ENDS, SEEDS, anchored, plan
from .reader_ba_long import require
from .reader_substeps_compare import _run_plan, read_report
from .structured_smoke import clock


def run(folder, seed, arch, end, sink, device, incoming, *, mini=False):
    begin = clock(device)
    parent, pin, _, _ = incoming
    order = plan(seed, end)
    if mini:
        require(device == "cpu" and parent["design"]["mini"] is True, "Expected a CPU fixture")
        order = order[:4*(end//BLOCK)]
    else:
        require(anchored(seed, arch, end, pin, parent), "Wrong interleaved history")
    return _run_plan(folder, seed, arch, "interleaved", end, sink, device, incoming,
                     mini, True, begin, order)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("seed", type=int, choices=SEEDS)
    cli.add_argument("arch", choices=("packet", "sequence"))
    cli.add_argument("end", type=int, choices=ENDS)
    cli.add_argument("--source-fd", type=int, required=True)
    cli.add_argument("--checkpoint-fd", type=int, required=True)
    cli.add_argument("--parent", type=Path, required=True)
    cli.add_argument("--receipt", type=Path, required=True)
    cli.add_argument("--pin", required=True)
    args = cli.parse_args()
    require(not args.folder.exists() and min(args.source_fd, args.checkpoint_fd) >= 3
            and args.source_fd != args.checkpoint_fd and torch.cuda.device_count() == 1,
            "Need a new folder, separate streams and one device")
    pin, size, _ = args.receipt.read_text().split()
    require(args.pin == pin and 365000000 < int(size) < 400000000, "Wrong receipt")
    parent = read_report(args.parent)
    torch.use_deterministic_algorithms(True)
    torch.cuda.set_per_process_memory_fraction(.0081)
    with os.fdopen(args.source_fd, "rb") as source, os.fdopen(args.checkpoint_fd, "wb") as sink:
        run(args.folder, args.seed, args.arch, args.end, sink, "cuda", (parent, pin, int(size), source))


if __name__ == "__main__":
    main()
