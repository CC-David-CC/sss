"""Replay matched AdamW controls from one sealed parent without writing checkpoints."""

import argparse
import gc
import json
import os
from pathlib import Path
import sys

import torch

from sss.suites.ascii_school.reader_coast import (
    ARMS, OFFSETS, PARAMETERS, contrasts, optimizer_step, source,
)
from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_signal import coincidences
from sss.suites.ascii_school.reader_substeps import SEEDS, panels
from sss.suites.ascii_school.reader_switch_early import subset
from tools.residual.reader_coast import ACTIVE, check, reference
from .dnpa_probe import identity
from .reader_ba_long import restore
from .reader_coast_step import Policy, distance
from .reader_compose import encode, take
from .reader_key_replay import sealed
from .reader_ordered import update
from .reader_signal import event_records
from .reader_signal_probe import familiar, observe, transitions
from .reader_substeps import initialized, verify_step
from .reader_switch_early import check_state, read
from .reader_switch_probe import prepare_sample
from .structured_continuation import check_split
from .structured_smoke import clock


def answer_split(net, opt, batches, device, parent):
    def advance(model, optimizer, batch):
        return update(model, optimizer, batch, "answer")

    start = parent["cursor"]
    proof = check_split(net, opt, batches, device, advance=advance)
    require((proof["split"], proof["step"]) == (1, 2), "Unexpected answer split")
    gc.collect()
    restore(net, opt, parent, device)
    check_state(net, opt, device, parent)
    return dict(proof, split=start+1, step=start+2)


def fork(net, opt, parent, bank, indices, sample, device, name, proof, anchor, *, offsets=OFFSETS):
    require(len(indices) == offsets[-1] and offsets[0] == 0 and offsets[-1] >= 2
            and list(offsets) == sorted(set(offsets)), "Wrong optimizer schedule")
    start = parent["cursor"]
    mark = clock(device)
    restore(net, opt, parent, device)
    check_state(net, opt, device, parent)
    policy = Policy(net, opt, name)
    restore_s = clock(device)-mark
    rows, events, flags, previous = [], [], {}, {}
    trained, cursor, norm = 0., 0, None
    for k, ref in zip(offsets, anchor["rows"], strict=True):
        mark = clock(device)
        for i in range(cursor, k):
            events.append(update(net, policy, take(bank, indices[i]), "answer"))
            if i == 1 and name == "answer":
                verify_step(net, opt, start+2)
                require(identity(net) == proof["model"], "Different measured answer split")
        if k:
            trained += clock(device)-mark
        mark = clock(device)
        actual = optimizer_step(name, k, start)
        verify_step(net, opt, actual)
        if name == "frozen":
            check_state(net, opt, device, parent)
        length, d = distance(net, parent, decay_steps=k if name == "decay" else 0)
        if not k:
            norm = length
        require(length == norm and (k or d == 0.), "Parent changed")
        observed, previous, flags[k] = observe(net, opt, sample, device, previous)
        require(k == ref["offset"] and start+k == ref["step"] and observed["rng"] == ref["rng"],
                "Unmatched exposure or RNG")
        if not k or name == "answer":
            require(all(observed[key] == ref[key] for key in observed), "Different answer reading")
        rows.append(dict(**observed, step=start+k, offset=k, opt_step=actual, displacement=d,
                         relative=d/norm, train_s=trained, probe_s=clock(device)-mark))
        cursor = k
    updates = event_records(events)
    require(updates[0] == anchor["updates"][0] and (name != "answer" or updates == anchor["updates"]),
            "Different answer updates")
    return dict(restore_s=restore_s, rows=rows, updates=updates, active=policy.active,
                active_count=policy.active_count), flags, norm


def run(root, seed, folder, stream):
    device = "cuda"
    begin = clock(device)
    data = panels()
    pins, old, child, cases, batches = source(root, seed, data)
    parent, length = sealed(folder, old)
    cfg = child["design"]
    require(cfg["torch"] == str(torch.__version__) and torch.get_default_dtype() == torch.float32,
            "Different stack")
    anchor = reference(root, seed)
    overlaps = [coincidences([cases[i] for i in ids]) for ids in batches]
    net, opt = initialized(seed, True, device, False)
    require(identity(net) == cfg["initial"] and sum(p.numel() for p in net.parameters()) == PARAMETERS,
            "Wrong initial reader")
    bank = encode(cases, device)
    indices = torch.tensor(batches, device=device)
    sample = {name: (row, familiar(row[-1])) for name, row in prepare_sample(subset(data)).items()}
    ready = clock(device)
    state = read(stream, parent, length)
    restore(net, opt, state, device)
    loaded = clock(device)
    proof = answer_split(net, opt, [take(bank, i) for i in indices[:2]], device, state)
    split = clock(device)
    print("Verified parent and answer split", seed, file=sys.stderr, flush=True)

    arms, flags, norm = {}, {}, None
    for name in ARMS:
        arm, flags[name], length = fork(net, opt, state, bank, indices, sample, device, name, proof, anchor)
        if name == "answer":
            norm = length
        require(length == norm and arm["active"] == ACTIVE and arm["active_count"] == PARAMETERS,
                "Changed model or active parameters")
        arms[name] = arm
        print("Completed", seed, name, clock(device)-begin, file=sys.stderr, flush=True)
        gc.collect()
    mark = clock(device)
    pairs = transitions(flags, schedule=contrasts)
    del flags
    restore(net, opt, state, device)
    check_state(net, opt, device, state)
    times = dict(setup=ready-begin, load=loaded-ready, split=split-loaded, verify=clock(device)-mark)
    report = dict(**pins, restart=proof, parent_norm=norm, arms=arms, pairs=pairs, timing=times,
                  peak=torch.cuda.max_memory_allocated(), elapsed=clock(device)-begin)
    check(report, pins, anchor, overlaps)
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
