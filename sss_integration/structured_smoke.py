"""Bounded practice/validation only. This entry point never constructs a held-out bank."""

import argparse
from dataclasses import asdict
from io import BytesIO
import json
import os
from pathlib import Path
from random import Random
import time

import torch

from sss.records import digest
from sss.suites.ascii_school.structured_teaching import panels, copy_group
from .dnpa_probe import identity
from .dnpa_regularization import full_match
from .structured_teaching import Learner, batch, objective
from .structured_probe import observe

SEED = 7310
CELLS = ("sequence_copy", "packet_copy", "sequence_off", "packet_off", "sequence_on", "packet_on")


def clock(device):
    if device == "cuda":
        torch.cuda.synchronize()
    return time.monotonic()


def train(model, optimizer, data):
    model.train()
    optimizer.zero_grad(set_to_none=True)
    x, y, support, matches = data
    scores = model(x, y[:, 0])
    loss, answer, trace = objective(scores, y, support, matches, model.taught)
    loss.backward()
    norm = torch.nn.utils.clip_grad_norm_(model.parameters(), 1., error_if_nonfinite=True)
    optimizer.step()
    # Opt in only when no diagnostic consumes the practice gradients.
    if os.environ.get("SSS_RELEASE_GRADS") == "1":
        optimizer.zero_grad(set_to_none=True)
    return torch.stack((answer, trace, norm)).detach()


def restart(model, optimizer, schedule, device):
    """Verify a split after update one, then restore initialization for measurement."""
    def state(cursor):
        return dict(cursor=cursor, net=model.state_dict(), opt=optimizer.state_dict(),
                    cpu=torch.get_rng_state(), gpu=torch.cuda.get_rng_state() if device == "cuda" else None)

    def restore(data):
        # The old step is already serialized. Avoid overlapping two complete
        # AdamW histories while moving the saved buffers back to the learner.
        optimizer.zero_grad(set_to_none=True)
        optimizer.state.clear()
        model.load_state_dict(data["net"])
        optimizer.load_state_dict(data["opt"])
        torch.set_rng_state(data["cpu"])
        if device == "cuda":
            torch.cuda.set_rng_state(data["gpu"])
        return data["cursor"]

    with BytesIO() as init, BytesIO() as split:
        torch.save(state(0), init)
        train(model, optimizer, schedule[0])
        torch.save(state(1), split)
        train(model, optimizer, schedule[1])
        expected = identity(model)
        with BytesIO() as ref:
            torch.save(state(2), ref)
            split.seek(0)
            # Load snapshots on the host. load_state_dict copies live weights and
            # optimizer buffers back to their devices. The comparison is on CPU.
            cursor = restore(torch.load(split, weights_only=True, map_location="cpu"))
            train(model, optimizer, schedule[cursor])
            ref.seek(0)
            if not full_match(state(cursor+1), torch.load(ref, weights_only=True, map_location="cpu")):
                raise ValueError("Restart mismatch")
        init.seek(0)
        restore(torch.load(init, weights_only=True, map_location="cpu"))
        optimizer.zero_grad(set_to_none=True)
        if device == "cuda":
            torch.cuda.empty_cache()
        return dict(split=cursor, step=cursor+1, model=expected)


def run(cell, groups, device, mini=False):
    start = clock(device)
    packet, condition = cell.split("_")
    data = {k: [copy_group(g["original"]) for g in rows] if condition == "copy" else rows
            for k, rows in groups.items()}
    practice = [g["original"] for g in data["practice"]]
    order = Random(SEED).sample(range(len(practice)), len(practice))
    schedule = [batch([practice[k] for k in order[i:i+8]], device) for i in range(0, len(order), 8)]
    torch.manual_seed(SEED)
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    model = Learner(packet == "packet", *((32, 64, 4, 4) if mini else ())).to(device)
    model.taught = condition == "on"
    init = identity(model)
    optimizer = torch.optim.AdamW(model.parameters(), lr=.0003, betas=(.9, .95), weight_decay=.01,
                                  foreach=False)
    checked = restart(model, optimizer, schedule, device)
    if identity(model) != init or optimizer.state:
        raise ValueError("Invalid initial state")
    rounds = []
    total = 0.
    for step in ((0, 1, 3) if mini else (0, 32, 96)):
        before = clock(device)
        events = []
        for i in range(0 if not rounds else rounds[-1]["step"], step):
            events.append(train(model, optimizer, schedule[i]))
        elapsed = clock(device)-before
        total += elapsed
        probe = clock(device)
        row = observe(model, data["validation"], device)
        row.update(step=step, train_s=total, probe_s=clock(device)-probe,
                   practice=torch.stack(events).mean(0).tolist() if events else None)
        rounds.append(row)
        print(cell, step, row["stages"][-1]["exact"], row["stages"][-1]["groups"], round(total, 3), flush=True)
    return dict(cell=cell, restart=checked, initial=init, final=identity(model),
                parameters=sum(p.numel() for p in model.parameters()),
                order=digest(order), seed=SEED, panels={k: digest([{n: asdict(v) for n, v in g.items()} for g in gs])
                                                        for k, gs in data.items()},
                train_tokens=len(practice)*(len(practice[0].tokens())+1), device=device,
                torch=str(torch.__version__), peak=torch.cuda.max_memory_allocated() if device == "cuda" else None,
                rounds=rounds, elapsed=clock(device)-start)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--cell", choices=CELLS)
    parser.add_argument("--device", choices=("cpu", "cuda"), required=True)
    args = parser.parse_args()
    torch.use_deterministic_algorithms(True)
    if args.device == "cuda":
        if torch.cuda.device_count() != 1:
            raise ValueError("Expected a single allocated GPU")
        torch.cuda.set_per_process_memory_fraction(.035)
    args.out.mkdir(exist_ok=True)
    start = clock(args.device)
    groups = panels()
    generation = clock(args.device)-start
    for cell in ([args.cell] if args.cell else CELLS):
        dest = args.out / (cell+".json")
        if dest.exists():
            raise FileExistsError(dest)
        row = run(cell, groups, args.device)
        with dest.open("x") as out:
            json.dump(dict(row, generation_s=generation), out, allow_nan=False)


if __name__ == "__main__":
    main()
