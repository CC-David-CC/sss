"""Run five short forks in one process from a single read-only parent stream."""

import argparse
import gc
import json
import os
from pathlib import Path
import sys

import torch

from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_signal import (
    EXECUTION, LOSSES, OFFSETS, UPDATE, coincidences, source,
)
from sss.suites.ascii_school.reader_substeps import SEEDS, panels
from sss.suites.ascii_school.reader_switch_early import subset
from tools.residual.reader_signal import PINS, check, reference
from .dnpa_probe import identity
from .reader_ba_long import restore
from .reader_compose import encode, take
from .reader_key_replay import sealed
from .reader_ordered import update
from .reader_signal_probe import familiar, observe, transitions
from .reader_substeps import initialized, verify_step
from .reader_switch_early import check_state, read, restart_from_parent
from .reader_switch_probe import prepare_sample
from .structured_smoke import clock


def event_records(events):
    records = []
    for values in torch.stack(events).tolist():
        r = dict(zip(UPDATE, values, strict=True))
        records.append(dict(**r, scale=min(1., 1./(r["norm"]+1.e-6))))
    return records


def fork(net, opt, parent, bank, indices, sample, device, signal, proof, baseline, *,
         offsets=OFFSETS, control=None):
    """Roll back before each arm, including the first one after the split check."""
    start = parent["cursor"]
    require(signal in EXECUTION and len(indices) == offsets[-1] and offsets[0] == 0
            and offsets[-1] >= 2 and list(offsets) == sorted(set(offsets))
            and (control is None) == (signal == "both"), "Wrong signal schedule")
    mark = clock(device)
    restore(net, opt, parent, device)
    check_state(net, opt, device, parent)
    restore_s = clock(device)-mark
    rows, events, flags, previous = [], [], {}, {}
    trained, cursor = 0., 0
    for j, (offset, ref) in enumerate(zip(offsets, baseline, strict=True)):
        mark = clock(device)
        for i in range(cursor, offset):
            events.append(update(net, opt, take(bank, indices[i]), signal))
            if i == 1 and signal == "both":
                require(identity(net) == proof["model"], "Changed two-step reference")
        if offset:
            trained += clock(device)-mark
        mark = clock(device)
        verify_step(net, opt, start+offset)
        observed, previous, flags[offset] = observe(net, opt, sample, device, previous)
        if signal == "both" or not offset:
            require(ref["step"] == start+offset and ref["offset"] == offset
                    and ref["model"] == observed["model"] and ref["scores"] == observed["scores"],
                    "Reference reading mismatch")
        if control is not None:
            same = control["rows"][j]
            require(observed["rng"] == same["rng"] and (offset or observed["native"] == same["native"]),
                    "Unmatched initial scores or random state")
        rows.append(dict(**observed, step=start+offset, offset=offset,
                         train_s=trained, probe_s=clock(device)-mark))
        cursor = offset
    updates = event_records(events)
    if control is not None:
        require(all(updates[0][k] == control["updates"][0][k] for k in LOSSES),
                "Changed starting losses")
    return dict(restore_s=restore_s, rows=rows, updates=updates), flags


def run(root, seed, folder, stream):
    device = "cuda"
    begin = clock(device)
    data = panels()
    pins, old, child, cases, batches = source(root, seed, data)
    parent, length = sealed(folder, old)
    cfg = child["design"]
    require(cfg["torch"] == str(torch.__version__) and torch.get_default_dtype() == torch.float32,
            "Different stack")
    baseline = reference(root, seed, old, child)
    overlaps = [coincidences([cases[i] for i in ids]) for ids in batches]
    net, opt = initialized(seed, True, device, False)
    require(identity(net) == cfg["initial"] and sum(p.numel() for p in net.parameters()) == 30451712,
            "Wrong initial reader")
    bank = encode(cases, device)
    indices = torch.tensor(batches, device=device)
    sample = {name: (row, familiar(row[-1])) for name, row in prepare_sample(subset(data)).items()}
    ready = clock(device)
    state = read(stream, parent, length)
    restore(net, opt, state, device)
    loaded = clock(device)
    proof = restart_from_parent(net, opt, [take(bank, i) for i in indices[:2]], device, state)
    require(proof == pins["restart"], "Split drift")
    split = clock(device)
    print("Verified parent and split", seed, file=sys.stderr, flush=True)

    arms, flags = {}, {}
    for signal in EXECUTION:
        arms[signal], flags[signal] = fork(net, opt, state, bank, indices, sample, device,
                                          signal, proof, baseline, control=arms.get("both"))
        print("Completed", seed, signal, clock(device)-begin, file=sys.stderr, flush=True)
        gc.collect()
    mark = clock(device)
    pairs = transitions(flags)
    del flags
    restore(net, opt, state, device)
    check_state(net, opt, device, state)
    times = dict(setup=ready-begin, load=loaded-ready, split=split-loaded, verify=clock(device)-mark)
    report = dict(**pins, early=PINS[seed], arms=arms, pairs=pairs, timing=times,
                  peak=torch.cuda.max_memory_allocated(), elapsed=clock(device)-begin)
    check(report, pins, baseline, overlaps)
    times["verify"] = clock(device)-mark
    report["elapsed"] = clock(device)-begin
    require(report["elapsed"] <= 900, "Exceeded time budget")
    return report


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("seed", type=int, choices=SEEDS)
    cli.add_argument("parent", type=Path)
    cli.add_argument("--source-fd", type=int, required=True)
    args = cli.parse_args()
    require(args.source_fd >= 3 and torch.cuda.device_count() == 1, "Require parent and one GPU")
    torch.use_deterministic_algorithms(True)
    torch.cuda.set_per_process_memory_fraction(.65)
    with os.fdopen(args.source_fd, "rb") as stream:
        report = run(args.root, args.seed, args.parent, stream)
    print(json.dumps(report, separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    main()
