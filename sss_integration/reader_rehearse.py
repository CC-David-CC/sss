"""Run one fixed rehearsal trajectory and preserve its next training state."""

import argparse
import gc
import json
import os
from pathlib import Path
import sys

import torch

from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_rehearse import (
    ASSISTED, OFFSETS, SEEDS, START, assigned, source,
)
from sss.suites.ascii_school.reader_signal import coincidences
from sss.suites.ascii_school.reader_substeps import panels
from sss.suites.ascii_school.reader_switch_early import subset
from tools.residual.reader_rehearse import anchor, check_anchor, check_arm, interval
from tools.residual.reader_rehearse_join import N, ORDER, binding, private_file, unpack
from .dnpa_probe import identity
from .reader_ba_long import restore
from .reader_compose import encode, take
from .reader_key_replay import sealed
from .reader_prevention import records
from .reader_rehearse_probe import observe
from .reader_rehearse_state import destination, save
from .reader_rehearse_update import advance, restart
from .reader_substeps import initialized, verify_step
from .reader_sustain import inputs
from .reader_sustain_probe import aligned
from .reader_switch_early import check_state, read
from .reader_switch_probe import prepare_sample
from .structured_smoke import clock


def pack(flags):
    raw = bytearray()
    for t, p, m in ORDER:
        x = flags[t][p][m]
        require(x.shape == (N,) and x.dtype == torch.bool, "Wrong membership")
        raw.extend(x.tolist())
    return bytes(raw)


def trajectory(net, opt, bank, ids, fields, name, sample, fit, device, old, proof, overlaps, pins, outputs):
    snapshots = []
    prior, flags, rows, chunks, prefix, models = {}, {}, [], [], [], []
    train_s, prev = 0., 0
    ref = {r["offset"]: r for r in old["rows"]}
    for t in OFFSETS:
        mark = clock(device)
        if t:
            events = []
            for i in range(prev, t):
                events.append(advance(net, opt, take(bank, ids[i]), fields, name, i+1))
                if i < 16:
                    models.append(identity(net))
                    if i == 1:
                        require(models[-1] == proof["model"], "Changed split")
            updates = records(events)
            del events
            for i, event in enumerate(updates, prev):
                require(all(event[k] == v for k, v in overlaps[i].items()), "Wrong composition draw")
                if i < 16:
                    prefix.append(event)
            chunks.append(interval(updates, prev, t, name))
            train_s += clock(device)-mark
        mark = clock(device)
        verify_step(net, opt, START+t)
        observation, prior, flags[t] = observe(net, opt, sample, fit, device, prior, t)
        row = dict(**observation, step=START+t, offset=t, train_s=train_s)
        if t == 0:
            check_anchor(row, ref[t])
        rows.append(dict(row, probe_s=clock(device)-mark))
        if name == "sham" and str(t) in pins["switch"]:
            require(row["model"] == pins["switch"][str(t)], "SWITCH anchor diverged")
        if t in outputs:
            snapshots.append(save(net, opt, device, pins, name, row, outputs[t]))
        prev = t
        print("Verified reading", name, t, flush=True, file=sys.stderr)
    return dict(rows=rows, snapshots=snapshots, intervals=chunks, prefix=prefix, prefix_models=models), pack(flags)


def run(root, seed, wave, folder, stream, path, outputs):
    require(tuple(sorted(outputs)) in (ASSISTED, ASSISTED[-1:]), "Unscheduled save")
    for offset, directory in outputs.items():
        destination(directory, offset)
    device = "cuda"
    begin = clock(device)
    name = assigned(seed, wave)
    data = panels()
    pins, old, child, cases, batches, banks = source(root, seed, data)
    parent, length = sealed(folder, old)
    cfg = child["design"]
    require(cfg["torch"] == str(torch.__version__) and torch.get_default_dtype() == torch.float32,
            "Different stack")
    ref = anchor(root, pins)
    prior = ref["arms"]["sham"]
    overlaps = [coincidences([cases[i] for i in batch]) for batch in batches]
    net, opt = initialized(seed, True, device, False)
    require(identity(net) == cfg["initial"] and sum(p.numel() for p in net.parameters()) == 30451712,
            "Wrong initial reader")
    bank = encode(cases, device)
    ids = torch.tensor(batches, device=device)
    fields = inputs(banks, pins, name, device)
    fit = encode(cases[:288], "cpu")
    sample = {p: (m, aligned(m[-1])) for p, m in prepare_sample(subset(data)).items()}
    del data, cases, batches, banks
    gc.collect()
    ready = clock(device)
    state = read(stream, parent, length)
    restore(net, opt, state, device)
    check_state(net, opt, device, state)
    loaded = clock(device)
    proof = restart(net, opt, bank, ids, fields, name, device, state)
    split = clock(device)
    if name == "sham":
        require(proof["model"] == cfg["restart"]["model"], "Unmatched SWITCH restart")
    print("Verified parent and split", seed, name, flush=True, file=sys.stderr)
    arm, raw = trajectory(net, opt, bank, ids, fields, name, sample, fit, device, prior, proof, overlaps, pins, outputs)
    mark = clock(device)
    seal = binding(pins, name, raw)
    unpack(pins, name, raw, seal)
    restore(net, opt, state, device)
    check_state(net, opt, device, state)
    times = dict(setup=ready-begin, load=loaded-ready, split=split-loaded, verify=clock(device)-mark)
    arm.update(wave=wave, restart=proof, timing=times, elapsed=clock(device)-begin,
               peak=torch.cuda.max_memory_allocated())
    check_arm(pins, name, arm, ref, {})
    private_file(path, raw)
    require(private_file(path) == raw, "Different written bits")
    times["verify"] = clock(device)-mark
    arm["elapsed"] = clock(device)-begin
    require(arm["elapsed"] < 8100, "Time budget exceeded")
    return dict(pins=pins, name=name, arm=arm, binding=seal)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("seed", type=int, choices=SEEDS)
    parser.add_argument("wave", type=int, choices=range(3))
    parser.add_argument("parent", type=Path)
    parser.add_argument("bits", type=Path)
    parser.add_argument("--source-fd", type=int, required=True)
    parser.add_argument("--final", type=Path, required=True)
    parser.add_argument("--boundary", type=Path)
    args = parser.parse_args()
    outputs = {ASSISTED[-1]: args.final}
    if args.boundary:
        outputs[ASSISTED[0]] = args.boundary
    require(torch.cuda.get_device_name(0) == "Tesla P4", "Changed accelerator")
    require(args.bits.name == "bits" and args.source_fd >= 3 and torch.cuda.device_count() == 1,
            "Require private bits, parent descriptor and one GPU")
    torch.use_deterministic_algorithms(True)
    torch.cuda.set_per_process_memory_fraction(.65)
    with os.fdopen(args.source_fd, "rb") as stream:
        result = run(args.root, args.seed, args.wave, args.parent, stream, args.bits, outputs)
    print(json.dumps(result, allow_nan=False, separators=(",", ":")))
