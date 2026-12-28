"""Test early versus delayed practice without modifying any field parent."""

import argparse
import gc
import json
import os
from pathlib import Path
import sys

import torch
from torch.nn import functional as F

from sss.records import digest
from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_prevention import (
    ARMS, OFFSETS, WINDOW, applied, contrasts, source,
)
from sss.suites.ascii_school.reader_signal import coincidences
from sss.suites.ascii_school.reader_substeps import SEEDS, panels
from sss.suites.ascii_school.reader_switch_early import subset
from tools.residual.reader_coast import reference
from tools.residual.reader_prevention import changes, check, match_anchor
from .dnpa_probe import identity
from .reader_ba_long import restore
from .reader_coast import answer_split
from .reader_compose import encode, take
from .reader_key_replay import sealed
from .reader_ordered import update
from .reader_prevention_probe import anchor_interval, histories, lag_pairs
from .reader_signal import event_records
from .reader_signal_probe import familiar, observe, transitions
from .reader_substeps import initialized, verify_step
from .reader_switch_early import check_state, read
from .reader_switch_probe import prepare_sample
from .structured_smoke import clock


def inputs(banks, pins, device):
    out = {}
    for mode, bank in banks.items():
        x = torch.tensor([[t for t, _ in batch] for batch in bank], device=device)
        y = torch.tensor([[a for _, a in batch] for batch in bank], device=device)
        require(x.shape == (WINDOW, 8, 99) and y.shape == (WINDOW, 8, 2), "Wrong field bank")
        pairs = [list(zip(a, b, strict=True)) for a, b in zip(x.tolist(), y.tolist(), strict=True)]
        require(digest(pairs) == pins["fields"][mode], "Field input drift")
        out[mode] = list(zip(x, y, strict=True))
    return out


def practice(net, opt, batch, bank, name, step):
    active = applied(name, step)
    if step > 2*WINDOW:
        return update(net, opt, batch, "answer"), None, active
    net.train()
    x, y = bank[(step-1) % WINDOW]
    logits = net(x, previous=y[:, 0])[-1][0]
    loss = F.cross_entropy(logits.flatten(0, 1), y.flatten())
    # A single-output loss does not connect to the auxiliary location heads.
    grads = torch.autograd.grad(loss, tuple(net.parameters()), allow_unused=True)
    connected = [g for g in grads if g is not None]
    require(connected and torch.stack([torch.isfinite(g).all() for g in connected]).all(),
            "Disconnected or nonfinite field gradient")
    event = update(net, opt, batch, "answer", extra_grads=grads if active else None)
    return event, loss.detach(), active


def records(events):
    base = event_records([e for e, _, _ in events])
    return [dict(update, field=None if v is None else float(v), applied=flag)
            for update, (_, v, flag) in zip(base, events, strict=True)]


def fork(net, opt, parent, bank, indices, fields, sample, device, name, proof, anchor, *,
         offsets=OFFSETS, sham=None):
    start = parent["cursor"]
    require(name in ARMS and (sham is None) == (name == "sham")
            and offsets[0] == 0 and list(offsets) == sorted(set(offsets))
            and len(indices) == offsets[-1] >= 2, "Wrong timing fork")
    ref = {row["offset"]: row for row in anchor["rows"]}
    side = fields["swap" if name.startswith("swap") else "target"]
    mark = clock(device)
    restore(net, opt, parent, device)
    check_state(net, opt, device, parent)
    restore_s = clock(device)-mark
    rows, events, models, intervals = [], [], [], []
    flags, previous, earlier = {}, {}, None
    trained, cursor = 0., 0
    for j, k in enumerate(offsets):
        mark = clock(device)
        for i in range(cursor, k):
            events.append(practice(net, opt, take(bank, indices[i]), side, name, i+1))
            if i < WINDOW:
                models.append(identity(net))
                if name.endswith("late"):
                    require(models[-1] == sham["prefix_models"][i], "Changed unassisted prefix")
                if i == 1 and name == "sham":
                    require(models[-1] == proof["model"], "Different two-step model")
        if k:
            trained += clock(device)-mark
        mark = clock(device)
        verify_step(net, opt, start+k)
        observed, previous, flags[k] = observe(net, opt, sample, device, previous)
        row = dict(**observed, step=start+k, offset=k, train_s=trained)
        if name == "sham" and k in ref:
            match_anchor(row, ref[k])
            if earlier is not None:
                transition = anchor_interval(earlier, previous)
                require(transition == changes(ref[k]["scores"]), "Different answer interval")
                intervals.append(transition)
            earlier = previous
        if sham is not None:
            control = sham["rows"][j]
            require(row["rng"] == control["rng"], "RNG changed")
            if not k or (k <= WINDOW and name.endswith("late")):
                require(all(row[key] == control[key] for key in observed), "Changed inactive reading")
        rows.append(dict(row, probe_s=clock(device)-mark))
        cursor = k
    result = records(events)
    if name == "sham":
        require(set(ref) <= set(offsets) and event_records([e for e, _, _ in events]) == anchor["updates"],
                "Different sham trajectory")
    return dict(restore_s=restore_s, rows=rows, updates=result, prefix_models=models), flags, intervals


def run(root, seed, folder, stream):
    device = "cuda"
    begin = clock(device)
    data = panels()
    pins, old, child, cases, batches, banks = source(root, seed, data)
    parent, length = sealed(folder, old)
    cfg = child["design"]
    require(cfg["torch"] == str(torch.__version__) and torch.get_default_dtype() == torch.float32,
            "Different stack")
    anchor = reference(root, seed)
    overlaps = [coincidences([cases[i] for i in ids]) for ids in batches]
    net, opt = initialized(seed, True, device, False)
    require(identity(net) == cfg["initial"] and sum(p.numel() for p in net.parameters()) == 30451712,
            "Wrong initial reader")
    bank = encode(cases, device)
    indices = torch.tensor(batches, device=device)
    fields = inputs(banks, pins, device)
    sample = {name: (row, familiar(row[-1])) for name, row in prepare_sample(subset(data)).items()}
    ready = clock(device)
    state = read(stream, parent, length)
    restore(net, opt, state, device)
    loaded = clock(device)
    proof = answer_split(net, opt, [take(bank, i) for i in indices[:2]], device, state)
    split = clock(device)
    print("Verified parent and answer split", seed, file=sys.stderr, flush=True)

    arms, flags, intervals = {}, {}, []
    for name in ARMS:
        arm, flags[name], matches = fork(net, opt, state, bank, indices, fields, sample, device,
                                         name, proof, anchor, sham=arms.get("sham"))
        intervals.extend(matches)
        arms[name] = arm
        print("Completed", seed, name, clock(device)-begin, file=sys.stderr, flush=True)
        gc.collect()
    mark = clock(device)
    pairs = transitions(flags, schedule=contrasts)
    matched, lag = histories(flags), lag_pairs(flags)
    del flags
    restore(net, opt, state, device)
    check_state(net, opt, device, state)
    times = dict(setup=ready-begin, load=loaded-ready, split=split-loaded, verify=clock(device)-mark)
    report = dict(**pins, restart=proof, anchor_changes=intervals, arms=arms, pairs=pairs,
                  histories=matched, lag_pairs=lag, timing=times,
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
