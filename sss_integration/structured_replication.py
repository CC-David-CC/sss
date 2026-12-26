"""Fixed paired runs. Only a frozen model enters the separate final assessment."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.structured_replication import SEEDS, SIZES, assessment, development, fingerprint
from .dnpa_probe import identity
from .structured_calibration import order, practice_fit
from .structured_locator import diagnostic
from .structured_probe import observe
from .structured_smoke import CELLS, clock, restart, train
from .structured_teaching import Learner, batch


def schedule():
    rows = []
    for size in SIZES:
        cells = CELLS[:2] if size == 1 else CELLS[2:]
        for i, seed in enumerate(SEEDS):
            offset = i % len(cells)
            rows.extend((size, seed, cell) for cell in cells[offset:]+cells[:offset])
    return rows


def fit(cell, seed, examples, validation, device, mini=False):
    start = clock(device)
    kind, setting = cell.split("_")
    copy = setting == "copy"
    size = len(examples[0].rows)
    if (size == 1) != copy or len(examples) != (768 if copy else 6144):
        raise ValueError("Wrong practice panel")
    ids = order(seed, True, 1 if copy else 8)
    torch.manual_seed(seed)
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    net = Learner(kind == "packet", *((32, 64, 4, 4) if mini else ())).to(device)
    net.taught = setting == "on"
    opt = torch.optim.AdamW(net.parameters(), lr=.0003, betas=(.9, .95), weight_decay=.01, foreach=False)
    init = identity(net)
    steps = (0, 1, 3) if mini else (0, 32, 96) if copy else (0, 96, 384, 768)
    batches = [batch([examples[i] for i in ids[j:j+8]], device) for j in range(0, steps[-1]*8, 8)]
    resume = restart(net, opt, batches, device)
    if opt.state or identity(net) != init:
        raise ValueError("Invalid starting state")
    rows = []
    cursor, trained = 0, 0.
    for step in steps:
        then = clock(device)
        events = [train(net, opt, batches[j]) for j in range(cursor, step)]
        trained += clock(device)-then
        then = clock(device)
        row = observe(net, validation, device)
        row.update(step=step, model=identity(net), train_s=trained,
                   first=practice_fit(net, batches[:6]),
                   recent=practice_fit(net, batches[max(0, step-6):step]) if step else None,
                   practice=torch.stack(events).mean(0).tolist() if events else None)
        row["probe_s"] = clock(device)-then
        rows.append(row)
        cursor = step
        print(size, seed, cell, step, "validation", sum(row["correct"]), sum(row["groups"]),
              round(trained, 3), flush=True)
    opt.zero_grad(set_to_none=True)
    net.eval()
    record = dict(cell=cell, seed=seed, size=size, device=device, torch=str(torch.__version__),
                  initial=init, restart=resume, parameters=sum(p.numel() for p in net.parameters()),
                  order=digest(ids), practice=digest([asdict(examples[i]) for i in ids]),
                  validation=fingerprint(validation), train_tokens=cursor*8*(4+4*size),
                  rows=rows, peak=torch.cuda.max_memory_allocated() if device == "cuda" else None)
    record["elapsed"] = clock(device)-start
    return net, record


def assess(net, groups, endpoint, device):
    start = clock(device)
    if net.training or identity(net) != endpoint["model"]:
        raise ValueError("Expected a frozen endpoint")
    size = len(groups[0]["original"].rows)
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    row = observe(net, groups, device)
    row.update(step=endpoint["step"], model=endpoint["model"], panel=fingerprint(groups))
    if size > 1:
        data = {k: batch([g[k] for g in groups], device) for k in groups[0]}
        row["locator"] = diagnostic(net, data, row, True)
    if identity(net) != endpoint["model"] or any(p.grad is not None for p in net.parameters()):
        raise ValueError("Changed assessment state")
    row["peak"] = torch.cuda.max_memory_allocated() if device == "cuda" else None
    row["elapsed"] = clock(device)-start
    return row


def main():
    p = argparse.ArgumentParser()
    p.add_argument("dest", type=Path)
    p.add_argument("--device", required=True, choices=("cpu", "cuda"))
    p.add_argument("--index", type=int, nargs="+", choices=range(len(schedule())))
    args = p.parse_args()
    torch.use_deterministic_algorithms(True)
    if args.device == "cuda":
        if torch.cuda.device_count() != 1:
            raise ValueError("Expected one GPU")
        torch.cuda.set_per_process_memory_fraction(.035)
    args.dest.mkdir(exist_ok=True)
    start = clock(args.device)
    practice, val = development()
    prep = clock(args.device)-start
    fresh = None
    for i, (size, seed, cell) in enumerate(schedule()):
        if args.index is not None and i not in args.index:
            continue
        dest = args.dest/f"{size}-{seed}-{cell}.json"
        if dest.exists():
            raise FileExistsError(dest)
        net, result = fit(cell, seed, practice[size], val[size], args.device)
        if fresh is None:
            start = clock(args.device)
            fresh = assessment()
            gen = clock(args.device)-start
        result.update(development_s=prep, generation_s=gen,
                      heldout=assess(net, fresh[size], result["rows"][-1], args.device))
        del net
        with dest.open("x") as f:
            json.dump(result, f, separators=(",", ":"), allow_nan=False)
            f.write("\n")
        print(i, "sealed", flush=True)


if __name__ == "__main__":
    main()
