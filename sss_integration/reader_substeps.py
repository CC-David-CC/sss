"""First 12,288-update block of sustained single-read practice."""

import argparse
from functools import partial
import gc
import json
import os
from pathlib import Path

import torch
from torch.utils.checkpoint import checkpoint

from sss.records import digest
from sss.suites.ascii_school.reader_address import SEEDS, order
from sss.suites.ascii_school.reader_compose import training
from sss.suites.ascii_school.reader_substeps import ENDPOINTS, READINGS, batches, panels
from .dnpa_probe import identity
from .reader_address import update
from .reader_compose import Composer, encode, take
from .reader_credit import stream_checkpoint
from .reader_substeps_eval import prepare_tests, probe
from .structured_continuation import check_split
from .structured_delayed import optimizer
from .structured_horizon import snapshot
from .structured_smoke import clock

PIN = "8bf63e4620ab4e5770d10b668e86cea0bc38cbaa62693000005603eda595610e"


def advance(net, opt, batch):
    # Keep block four intact for the sequence field-probability hook.
    layers = [net.layers[i] for i in (0, 1, 2, 4)]
    for layer in layers:
        layer.forward = partial(checkpoint, layer.forward, use_reentrant=False)
    try:
        return update(net, opt, batch, "route")
    finally:
        for layer in layers:
            del layer.forward


def split_test(net, opt, schedule, device):
    # First two calls form a native reference. Replay and actual training
    # must reproduce it using recomputation under the original memory cap.
    native = iter((True, True, False))

    def step(model, optimizer, batch):
        if next(native):
            return update(model, optimizer, batch, "route")
        return advance(model, optimizer, batch)

    return check_split(net, opt, schedule, device, advance=step)


def initialized(seed, packet, device, mini):
    torch.manual_seed(seed)
    net = Composer(packet, *((32, 64, 4, 8) if mini else ())).to(device)
    return net, optimizer(net)


def verify_step(net, opt, step):
    if (len(opt.state) != len(list(net.parameters())) or
            any(int(s["step"]) != step for s in opt.state.values()) or
            any(p.grad is not None for p in net.parameters())):
        raise ValueError("Wrong optimizer step or residual gradients")


def run(folder, seed, arch, stream, device="cuda", *, mini=False):
    if seed not in SEEDS or arch not in ("packet", "sequence"):
        raise ValueError("Invalid staged reader")
    start = clock(device)
    folder.mkdir()
    data = panels()
    plan = batches(seed, "staged", ENDPOINTS[0])
    ids = [i for _, b in plan for i in b]
    if (digest(data) != PIN or ids[:18432] != order(seed)
            or any(task != "V" for task, _ in plan)):
        raise ValueError("Changed development data or practice order")
    cases = training(data, True)
    if len(cases) != 1536:
        raise ValueError("Wrong practice size")
    steps = [0, 2] if mini else [s for s in READINGS if s <= ENDPOINTS[0]]
    prepared = prepare_tests({k: v[:2] for k, v in data.items()} if mini else data)
    index = torch.tensor(ids[:steps[-1]*8], device=device).view(-1, 8)
    bank = encode(cases, device)
    args = seed, arch == "packet", device, mini
    net, opt = initialized(*args)
    initial = identity(net)
    params = sum(p.numel() for p in net.parameters())
    if not mini and params != 30451712:
        raise ValueError("Parameter count changed")
    ready = clock(device)
    proof = split_test(net, opt, [take(bank, v) for v in index[:2]], device)
    del net, opt
    gc.collect()
    if device == "cuda":
        torch.cuda.empty_cache()
    net, opt = initialized(*args)
    if opt.state or identity(net) != initial or proof["model"] == initial:
        raise ValueError("Failed to restore initialization")
    print("split verified", seed, arch, proof, flush=True)
    design = dict(seed=seed, arch=arch, schedule="staged", start=0, steps=steps, initial=initial,
                  restart=proof, parameters=params, torch=str(torch.__version__), device=device,
                  tokens=steps[-1]*800, panels=PIN, order=digest(plan[:steps[-1]]),
                  practice=digest([r.inputs() for r in cases]), recompute=[1, 2, 3, 5], mini=mini)
    report = dict(design=design, setup_s=ready-start, split_s=clock(device)-ready, rows=[])
    trained = 0.
    cursor = 0
    for step in steps:
        mark = clock(device)
        events = []
        for i in range(cursor, step):
            events.append(advance(net, opt, take(bank, index[i])))
            if i == 1:
                verify_step(net, opt, 2)
                if identity(net) != proof["model"]:
                    raise ValueError("First two measured updates diverged")
                print("verified measured AdamW step 2", proof["model"], flush=True)
        trained += clock(device)-mark
        mark = clock(device)
        if step:
            verify_step(net, opt, step)
        pin = identity(net)
        scores = probe(net, prepared, device, step == steps[-1])
        if identity(net) != pin or any(p.grad is not None for p in net.parameters()):
            raise ValueError("Probe modified reader")
        row = dict(step=step, model=pin, train_s=trained, scores=scores,
                   interval=torch.stack(events).mean(0).tolist() if events else None,
                   probe_s=clock(device)-mark, elapsed=clock(device)-start)
        report["rows"].append(row)
        with (folder/f"step-{step}.json").open("x") as f:
            json.dump(row, f, allow_nan=False, separators=(",", ":"))
        print("staged", seed, arch, step, [(k, s["fields"]["26"]["stages"][-1]["exact"],
              sum(s["fields"]["26"]["groups"])) for k, s in scores.items()], round(row["elapsed"], 2),
              flush=True)
        cursor = step
    del bank, prepared, index
    gc.collect()
    report["peak"] = torch.cuda.max_memory_allocated() if device == "cuda" else None
    mark = clock(device)
    report["sha256"] = stream_checkpoint(snapshot(net, opt, design, report, device), stream)
    report.update(save_s=clock(device)-mark, elapsed=clock(device)-start)
    with (folder/"run.json").open("x") as f:
        json.dump(report, f, allow_nan=False, separators=(",", ":"))
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("seed", type=int, choices=SEEDS)
    parser.add_argument("arch", choices=("packet", "sequence"))
    parser.add_argument("--checkpoint-fd", type=int, required=True)
    a = parser.parse_args()
    if a.checkpoint_fd < 3 or torch.cuda.device_count() != 1:
        parser.error("Requires a separate checkpoint stream and one visible GPU")
    torch.use_deterministic_algorithms(True)
    torch.cuda.set_per_process_memory_fraction(.0081)
    with os.fdopen(a.checkpoint_fd, "wb") as stream:
        run(a.folder, a.seed, a.arch, stream)


if __name__ == "__main__":
    main()
