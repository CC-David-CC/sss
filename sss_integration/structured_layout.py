"""From-scratch 30M layout experiment. See structured-teaching/rebinding/START.md."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.structured_layout import CELLS, COPY, SEEDS, STEPS, schedule
from sss.suites.ascii_school.structured_teaching import copy_group, panels
from .dnpa_probe import identity
from .structured_calibration import order, practice_fit
from .structured_continuation import measure
from .structured_delayed import optimizer
from .structured_extension import write_state
from .structured_rebinding import transform
from .structured_smoke import clock, restart, train
from .structured_switch import minibatch
from .structured_teaching import Learner, batch


def epoch(bank, ids, j, change, device):
    # Here fixed means the untouched original. The post-fit 'fixed'
    # intervention instead holds a new permutation constant.
    current = transform(bank, "order", j)[0] if change else bank
    ready = tuple(x.to(device) for x in current)
    return [minibatch(ready, ids, i) for i in range(j*96, (j+1)*96)]


def run(seed, cell, out, dest, *, mini=False):
    if (seed, cell) not in schedule():
        raise ValueError("Unregistered layout cell")
    device = "cpu" if mini else "cuda"
    start = clock(device)
    copy, change = cell in COPY, cell.endswith("_order")
    steps = (0, 32, 96) if copy else STEPS
    if mini and not copy:
        steps = steps[:2]
    data = panels()
    entries = [g["original"] for g in data["practice"]]
    val = data["validation"]
    if copy:
        entries = [copy_group(e)["original"] for e in entries]
        val = [copy_group(g["original"]) for g in val]
    ids = order(seed, False, steps[-1]//96)
    bank = batch(entries, "cpu")
    fixed = epoch(bank, ids, 0, False, device)
    current = epoch(bank, ids, 0, True, device) if change else fixed
    torch.manual_seed(seed)
    net = Learner(cell.startswith("packet"), *((32, 64, 4, 8) if mini else ())).to(device)
    net.taught = "_on_" in cell
    opt = optimizer(net)
    info = dict(seed=seed, cell=cell, initial=identity(net), order=digest(ids),
                practice=digest([asdict(e) for e in entries]),
                validation=digest([{k: asdict(v) for k, v in g.items()} for g in val]),
                device=device, torch=str(torch.__version__), steps=list(steps),
                parameters=sum(p.numel() for p in net.parameters()),
                train_tokens=steps[-1]*8*(bank[0].size(1)+1))
    before = clock(device)
    proof = restart(net, opt, current, device)
    if identity(net) != info["initial"] or opt.state:
        raise ValueError("Restart changed initialization")
    info.update(setup_s=before-start, restart=proof, restart_s=clock(device)-before)
    print(json.dumps(info, allow_nan=False), file=out, flush=True)
    cursor = 0
    training = prep = 0.
    for step in steps:
        events = []
        while cursor < step:
            j, offset = divmod(cursor, 96)
            if j and not offset:
                before = clock(device)
                current = epoch(bank, ids, j, change, device)
                prep += clock(device)-before
            count = min(96-offset, step-cursor)
            before = clock(device)
            events.extend(train(net, opt, b) for b in current[offset:offset+count])
            training += clock(device)-before
            cursor += count
        before = clock(device)
        row = measure(net, val, fixed, device)
        fit = sum(practice_fit(net, current))
        if not change and fit != row["fit"]:
            raise ValueError("Original practice replay mismatch")
        row.update(step=step, train_s=training, prep_s=prep, transformed=fit,
                   practice=torch.stack(events).mean(0).tolist() if events else None,
                   peak=torch.cuda.max_memory_allocated() if device == "cuda" else None,
                   probe_s=clock(device)-before, elapsed=clock(device)-start)
        print(json.dumps(row, allow_nan=False, separators=(",", ":")), file=out, flush=True)
        print(seed, cell, step, row["fit"], fit, sum(row["correct"]), sum(row["groups"]),
              round(row["elapsed"], 2), flush=True)
    return write_state(net, opt, cursor, info, device, dest)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("seed", type=int, choices=SEEDS)
    p.add_argument("cell", choices=COPY+CELLS)
    p.add_argument("--checkpoint-fd", type=int, required=True)
    a = p.parse_args()
    if torch.cuda.device_count() != 1:
        raise ValueError("Expected one allocated GPU")
    torch.use_deterministic_algorithms(True)
    torch.cuda.set_per_process_memory_fraction(.035)
    torch.cuda.reset_peak_memory_stats()
    with a.out.open("x") as out, open(a.checkpoint_fd, "wb") as dest:
        receipt = run(a.seed, a.cell, out, dest)
    with a.out.with_suffix(".receipt.json").open("x") as f:
        print(json.dumps(receipt, allow_nan=False), file=f)
    print(receipt, flush=True)


if __name__ == "__main__":
    main()
