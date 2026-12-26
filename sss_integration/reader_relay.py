"""Private deterministic cache of frozen one-call answers for the relay diagnostic."""

import argparse
import json
from pathlib import Path
from time import perf_counter

import torch

from sss.records import digest
from sss.suites.ascii_school.reader_relay import PRACTICE, READERS, disjoint, fresh, items
from .reader_chain import read
from .reader_exchange import run

PANEL = "9fa85162abef97e25cea58ede5871ea68ba40ad1d504eaa805b9726cbc2dae25"


def collect(net, bank):
    if digest([v.tokens() for v in bank.values()]) != PANEL:
        raise ValueError("Wrong relay panel")
    records, timings, answers = {}, {}, {}
    for shifted, name in enumerate(("original", "recoded")):
        subset = {k: v for k, v in bank.items() if k[1]//2 == shifted}
        began = perf_counter()
        free, _, _, record = read(net, subset, 16)
        timings[name] = perf_counter()-began
        records[name] = record
        answers.update(free)
    return dict(relay=PANEL, practice_stream=PRACTICE, calls=records, seconds=timings,
                private_cache=[answers[k] for k in bank])


def measure(root, name, expected, practice):
    if name not in READERS:
        raise ValueError("Unknown reader")
    seed, cell, mode = ((7311, "packet_on", name) if name in ("repeat", "new")
                        else (7611, name, "single"))
    began = perf_counter()
    groups = fresh()
    disjoint(groups, practice.read_bytes())
    bank = items(groups)
    prepared = perf_counter()-began

    def assess(net, _):
        return collect(net, bank)

    result = run(root, seed, cell, mode, expected, assessment=assess)
    result.update(name=name, prepare_s=prepared, total_s=perf_counter()-began, batch=16)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("practice", type=Path)
    parser.add_argument("name", choices=READERS)
    parser.add_argument("expected")
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    torch.use_deterministic_algorithms(True)
    result = measure(args.root, args.name, args.expected, args.practice)
    with args.target.open("x") as f:
        json.dump(result, f, allow_nan=False, separators=(",", ":"))
    print(args.name, result["calls"], result["total_s"])


if __name__ == "__main__":
    main()
