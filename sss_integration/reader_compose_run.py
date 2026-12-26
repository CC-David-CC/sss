"""Fixed validation-only 576-step screen. No protected panels or early exits."""

import argparse
from io import BytesIO
import json
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.reader_compose import OMIT, STEPS, schedule, tables, training
from .dnpa_probe import identity
from .dnpa_regularization import full_match
from .reader_compose import Composer, encode, take, update
from .reader_compose_eval import evaluate, prepare
from .structured_delayed import optimizer
from .structured_smoke import clock

CELLS = tuple(f"{arch}_{name}" for name in ("single", "off", "correct", "shuffled")
              for arch in ("packet", "sequence"))


def restart(net, opt, data, condition, device, *, advance=update):
    def save(step):
        f = BytesIO()
        state = dict(net=net.state_dict(), opt=opt.state_dict(), cursor=step,
                     cpu=torch.get_rng_state(), gpu=torch.cuda.get_rng_state() if device == "cuda" else None)
        torch.save(state, f)
        f.seek(0)
        return f

    def restore(f):
        state = torch.load(f, weights_only=True, map_location="cpu")
        opt.state.clear()
        net.load_state_dict(state["net"])
        opt.load_state_dict(state["opt"])
        torch.set_rng_state(state["cpu"])
        if device == "cuda":
            torch.cuda.set_rng_state(state["gpu"])
        return state["cursor"]

    start = save(0)
    advance(net, opt, data[0], condition)
    split = save(1)
    advance(net, opt, data[1], condition)
    full = save(2)
    i = restore(split)
    advance(net, opt, data[i], condition)
    actual = save(i+1)
    if i != 1 or not full_match(torch.load(full, weights_only=True, map_location="cpu"),
                                torch.load(actual, weights_only=True, map_location="cpu")):
        raise ValueError("Restart divergence")
    result = dict(split=1, step=2, model=identity(net))
    restore(start)
    return result


def run(folder, cell, device, mini=False):
    if cell not in CELLS:
        raise ValueError("Unknown study cell")
    start = clock(device)
    arch, name = cell.split("_")
    single = name == "single"
    condition = "correct" if single else name
    steps = (0, 2) if mini else STEPS
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    data = tables()
    cases = training(data, single)
    indices = schedule(single)[:steps[-1]*8]
    bank = encode(cases, device)
    batches = [take(bank, ids) for ids in torch.tensor(indices, device=device).view(-1, 8)]
    prepared = prepare({k: v[:2] for k, v in data.items()} if mini else data, single)
    torch.manual_seed(7610)
    net = Composer(arch == "packet", *((32, 64, 4, 4) if mini else ())).to(device)
    opt = optimizer(net)
    initial = identity(net)
    count = sum(p.numel() for p in net.parameters())
    proof = restart(net, opt, batches, condition, device)
    if opt.state or identity(net) != initial or (not mini and count != 30451712):
        raise ValueError("Changed start")
    design = dict(cell=cell, seed=7610, omitted=list(OMIT), steps=list(steps), initial=initial, parameters=count,
                  device=device, torch=str(torch.__version__), restart=proof, tokens=len(indices)*100,
                  practice=digest([r.inputs() for r in cases]), order=digest(indices), tables=digest(data))
    record = dict(design=design, setup_s=clock(device)-start, rows=[])
    folder.mkdir()
    cursor, trained = 0, 0.
    for step in steps:
        begin = clock(device)
        events = [update(net, opt, b, condition) for b in batches[cursor:step]]
        trained += clock(device)-begin
        cursor = step
        begin = clock(device)
        pin = identity(net)
        row = dict(model=pin, step=step, train_s=trained,
                   interval=torch.stack(events).mean(0).tolist() if events else None,
                   scores=evaluate(net, prepared, device))
        if identity(net) != pin or any(p.grad is not None for p in net.parameters()):
            raise ValueError("Changed reader")
        row.update(probe_s=clock(device)-begin, elapsed=clock(device)-start)
        record["rows"].append(row)
        with (folder/f"step-{step}.json").open("x") as f:
            json.dump(row, f, allow_nan=False, separators=(",", ":"))
        print(cell, step, [(split, key, v["stages"][-1]["exact"], sum(v["groups"]))
                           for split, p in row["scores"].items() for key, v in p["cells"].items()],
              round(row["elapsed"], 2), flush=True)
    record.update(peak=torch.cuda.max_memory_allocated() if device == "cuda" else None,
                  elapsed=clock(device)-start)
    with (folder/"run.json").open("x") as f:
        json.dump(record, f, allow_nan=False, separators=(",", ":"))
    return record


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--device", choices=("cpu", "cuda"), required=True)
    p.add_argument("--cell", choices=CELLS, required=True)
    args = p.parse_args()
    torch.use_deterministic_algorithms(True)
    if args.device == "cuda":
        if torch.cuda.device_count() != 1:
            raise ValueError("One device required")
        torch.cuda.set_per_process_memory_fraction(.65)
    run(**vars(args))


if __name__ == "__main__":
    main()
