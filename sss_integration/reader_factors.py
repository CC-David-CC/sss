"""Matched off-diagonal runs. Only the source of the epoch permutations changes."""

import argparse
import os
from pathlib import Path

import torch

from sss.suites.ascii_school.reader_factors import CELLS, SEEDS, assignments
from .reader_address import clock, metrics, order, tables, train, update


def run(folder, cell, seed, permutation, device, mini=False, stream=None):
    if (permutation, cell) not in assignments(seed):
        raise ValueError("Expected a registered change of order")
    return train(folder, cell, device, mini, stream, clock(device), seed, tables(), order(permutation),
                 update, metrics(cell.startswith("packet")))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--cell", choices=CELLS, required=True)
    p.add_argument("--seed", type=int, choices=SEEDS, required=True)
    p.add_argument("--permutation", type=int, choices=SEEDS, required=True)
    p.add_argument("--device", choices=("cuda", "cpu"), required=True)
    p.add_argument("--checkpoint-fd", type=int)
    a = p.parse_args()
    torch.use_deterministic_algorithms(True)
    if a.device == "cuda":
        if torch.cuda.device_count() != 1:
            raise ValueError("One device required")
        torch.cuda.set_per_process_memory_fraction(.65)
    args = a.folder, a.cell, a.seed, a.permutation, a.device
    if a.checkpoint_fd is None:
        run(*args)
    else:
        if a.checkpoint_fd < 3:
            p.error("Use a dedicated checkpoint descriptor")
        with os.fdopen(a.checkpoint_fd, "wb") as stream:
            run(*args, stream=stream)


if __name__ == "__main__":
    main()
