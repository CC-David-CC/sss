"""Run one fixed SUSTAIN arm from a sealed field checkpoint. No weight writes."""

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
from sss.suites.ascii_school.reader_signal import coincidences
from sss.suites.ascii_school.reader_substeps import panels
from sss.suites.ascii_school.reader_sustain import (
    ANCHOR, ARMS, METRICS, OFFSETS, SEEDS, SPLITS, START, WITHDRAW, assigned, source,
)
from sss.suites.ascii_school.reader_switch_early import subset
from tools.residual.reader_sustain import anchor, check_anchor, check_arm, interval
from tools.residual.reader_sustain_join import N, ORDER, binding, private_file, unpack
from .dnpa_probe import identity
from .reader_ba_long import restore
from .reader_compose import encode, take
from .reader_key_replay import sealed
from .reader_ordered import update
from .reader_prevention import records
from .reader_substeps import initialized, verify_step
from .reader_sustain_probe import aligned, observe
from .reader_switch_early import check_state, read
from .reader_switch_probe import prepare_sample
from .structured_continuation import check_split
from .structured_smoke import clock


def inputs(banks, pins, name, device):
    mode = "swap" if name == "swap" else "target"
    batches = banks[mode]
    x = torch.tensor([[v for v, _ in batch] for batch in batches], device=device)
    y = torch.tensor([[v for _, v in batch] for batch in batches], device=device)
    require(x.shape == (WITHDRAW, 8, 99) and y.shape == (WITHDRAW, 8, 2), "Wrong field shape")
    pairs = [list(zip(a, b, strict=True)) for a, b in zip(x.tolist(), y.tolist(), strict=True)]
    require(digest(pairs) == pins["fields"][mode], "Different practice inputs")
    return x, y


def advance(net, opt, batch, fields, name, t):
    """Discarding a gradient still charges the forward and backward passes."""
    require(name in ARMS and 1 <= t <= OFFSETS[-1], "Unregistered update")
    if t > WITHDRAW:
        return update(net, opt, batch, "answer"), None, False
    active = name != "sham"
    net.train()
    x, y = (v[t-1] for v in fields)
    logits = net(x, previous=y[:, 0])[-1][0]
    loss = F.cross_entropy(logits.flatten(0, 1), y.flatten())
    grads = torch.autograd.grad(loss, tuple(net.parameters()), allow_unused=True)
    connected = [g for g in grads if g is not None]
    require(connected and torch.stack([torch.isfinite(g).all() for g in connected]).all(),
            "Invalid extra gradients")
    measured = update(net, opt, batch, "answer", extra_grads=grads if active else None)
    return measured, loss.detach(), active


def restart(net, opt, bank, ids, fields, name, device, parent):
    def step(model, optimizer, t):
        advance(model, optimizer, take(bank, ids[t-1]), fields, name, t)

    proof = check_split(net, opt, [1, 2], device, advance=step)
    require(proof["split"] == 1 and proof["step"] == 2, "Wrong split")
    gc.collect()
    restore(net, opt, parent, device)
    check_state(net, opt, device, parent)
    return dict(proof, split=parent["cursor"]+1, step=parent["cursor"]+2)


def pack(flags):
    raw = bytearray()
    for t, p, m in ORDER:
        x = flags[t][p][m]
        require(x.shape == (N,) and x.dtype == torch.bool, "Wrong membership")
        raw.extend(x.tolist())
    return bytes(raw)


def trajectory(net, opt, bank, ids, fields, name, sample, fit, device, old, proof, overlaps):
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
                    require(models[-1] == old["prefix_models"][i], "Changed prefix model")
                    if i == 1:
                        require(models[-1] == proof["model"], "Changed split")
            updates = records(events)
            del events
            for i, event in enumerate(updates, prev):
                require(all(event[k] == v for k, v in overlaps[i].items()), "Wrong composition draw")
                if i < 16:
                    require(event == old["updates"][i], "Changed prefix losses")
                    prefix.append(event)
                if name == "sham" and i < 128:
                    require(all(event[k] == v for k, v in old["updates"][i].items() if k != "field"),
                            "Changed answer trajectory")
            chunks.append(interval(updates, prev, t, name))
            train_s += clock(device)-mark
        mark = clock(device)
        verify_step(net, opt, START+t)
        observation, prior, flags[t] = observe(net, opt, sample, fit, device, prior)
        row = dict(**observation, step=START+t, offset=t, train_s=train_s)
        if t <= 16 or (t == 128 and name == "sham"):
            check_anchor(row, ref[t])
        rows.append(dict(row, probe_s=clock(device)-mark))
        prev = t
        print("Verified reading", name, t, flush=True, file=sys.stderr)
    return dict(rows=rows, intervals=chunks, prefix=prefix, prefix_models=models), pack(flags)


def run(root, seed, wave, folder, stream, path):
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
    prior = ref["arms"][ANCHOR[name]]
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
    require(proof["model"] == prior["prefix_models"][1], "Unmatched restart")
    print("Verified parent and split", seed, name, flush=True, file=sys.stderr)
    arm, raw = trajectory(net, opt, bank, ids, fields, name, sample, fit, device, prior, proof, overlaps)
    mark = clock(device)
    seal = binding(pins, name, raw)
    unpack(pins, name, raw, seal)
    restore(net, opt, state, device)
    check_state(net, opt, device, state)
    times = dict(setup=ready-begin, load=loaded-ready, split=split-loaded, verify=clock(device)-mark)
    arm.update(wave=wave, restart=proof, timing=times, elapsed=clock(device)-begin,
               peak=torch.cuda.max_memory_allocated())
    check_arm(seed, name, arm, ref, {})
    private_file(path, raw)
    require(private_file(path) == raw, "Different written bits")
    times["verify"] = clock(device)-mark
    arm["elapsed"] = clock(device)-begin
    require(arm["elapsed"] < 1800, "Time budget exceeded")
    return dict(pins=pins, name=name, arm=arm, binding=seal)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("seed", type=int, choices=SEEDS)
    parser.add_argument("wave", type=int, choices=range(3))
    parser.add_argument("parent", type=Path)
    parser.add_argument("bits", type=Path)
    parser.add_argument("--source-fd", type=int, required=True)
    args = parser.parse_args()
    require(args.bits.name == "bits" and args.source_fd >= 3 and torch.cuda.device_count() == 1,
            "Require private bits, parent descriptor and one GPU")
    torch.use_deterministic_algorithms(True)
    torch.cuda.set_per_process_memory_fraction(.65)
    with os.fdopen(args.source_fd, "rb") as stream:
        result = run(args.root, args.seed, args.wave, args.parent, stream, args.bits)
    print(json.dumps(result, allow_nan=False, separators=(",", ":")))
