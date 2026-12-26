"""Auxiliary answer depth versus native row credit. Same free reader in all cells."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path

import torch
from torch.nn import functional as F

from sss.records import digest
from sss.suites.ascii_school.reader_compose import OMIT, schedule, tables, training
from .dnpa_probe import identity
from .dnpa_regularization import full_match
from .reader_compose import Composer, encode, loss, take
from .reader_compose_eval import evaluate, prepare
from .reader_compose_run import restart
from .structured_delayed import optimizer
from .structured_horizon import snapshot, store
from .structured_smoke import clock

STEPS = (0, 96, 288, 576, 1152, 1728, 2304)
SEED = 7611
SIGNALS = ("baseline", "early", "early_shift", "later", "later_shift", "route", "route_shift")
CELLS = tuple(f"{arch}_{name}" for name in SIGNALS for arch in ("packet", "sequence"))


def ordered():
    from random import Random
    rng = Random(SEED)
    return [i for _ in range(12) for i in rng.sample(range(1536), 1536)]


def terms(stages, target, support):
    if len(stages) != 4:
        raise ValueError("Need four stages")
    y, row = target[:, 0], support[:, 0]
    result = {}
    for name, i in (("early", 0), ("later", 2)):
        logits = stages[i][0][:, 0]
        result[name] = F.cross_entropy(logits, y)
        result[name+"_shift"] = F.cross_entropy(logits, y.roll(1))
    log_route = stages[1][2].clamp_min(1.e-12).log()
    result["route"] = F.nll_loss(log_route, row)
    result["route_shift"] = F.nll_loss(log_route, row.roll(1))
    return result


def update(net, opt, data, condition):
    if condition not in SIGNALS:
        raise ValueError("Wrong signal")
    x, second, y, support, match = data
    if second is not None:
        raise ValueError("Only the one-call control is eligible")
    net.train()
    opt.zero_grad(set_to_none=True)
    stages = net(x, None, y[:, 0])
    normal, answer, hint, overlap = loss(stages, y, support, match, "correct")
    extra = terms(stages, y, support)
    # Keep the same backwards graph for all arms, including zero weight controls.
    objective = normal+sum((.25 if k == condition else 0.)*v for k, v in extra.items())
    objective.backward()
    norm = torch.nn.utils.clip_grad_norm_(net.parameters(), 1., error_if_nonfinite=True)
    opt.step()
    opt.zero_grad(set_to_none=True)
    equal = (y[:, 0] == y[:, 0].roll(1)).float().mean()
    return torch.stack((answer, hint, norm, equal, overlap[0], *extra.values())).detach()


def stream_checkpoint(state, stream):
    """Validate a complete restart before sending to an external archive sink."""
    buffer = BytesIO()
    torch.save(state, buffer)
    buffer.seek(0)
    if not full_match(state, torch.load(buffer, map_location="cpu", weights_only=True)):
        raise ValueError("Checkpoint readback failed")
    payload = buffer.getbuffer()
    pin = sha256(payload).hexdigest()
    if stream.write(payload) != len(payload):
        raise OSError("Short checkpoint write")
    stream.flush()
    return pin


def run(folder, cell, device, mini=False, stream=None):
    if cell not in CELLS:
        raise ValueError("Wrong credit cell")
    begin = clock(device)
    data = tables()
    ids = ordered()
    if ids[:4608] != schedule(True, SEED) or len(ids) != 8*STEPS[-1]:
        raise ValueError("Wrong prefix")
    return train(folder, cell, device, mini, stream, begin, SEED, data, ids, update, SIGNALS[1:])


def train(folder, cell, device, mini, stream, begin, seed, data, ids, advance, metrics,
          *, readings=STEPS, draws=None, omitted=None):
    """Common optimizer, replay, measurements and restart state."""
    arch, signal = cell.split("_", 1)
    steps = (0, 2) if mini else readings
    single = omitted is None
    fold = OMIT if single else omitted
    cases = training(data, single, fold)
    if (len(ids) != 8*readings[-1] or len(cases) != (1536 if single else 2304)
            or (draws is not None and len(draws) != len(ids))):
        raise ValueError("Wrong practice budget")
    ids = ids[:8*steps[-1]]
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    bank = encode(cases, device)
    index = torch.tensor(ids, device=device).view(-1, 8)
    labels = None if draws is None else torch.tensor(draws[:len(ids)], device=device).view(-1, 8)

    def batch(i, idx):
        example = take(bank, idx)
        return example if labels is None else (*example, labels[i])

    prepared = prepare({k: v[:2] for k, v in data.items()} if mini else data, single, fold)
    torch.manual_seed(seed)
    net = Composer(arch == "packet", *((32, 64, 4, 8) if mini else ())).to(device)
    opt = optimizer(net)
    initial = identity(net)
    proof = restart(net, opt, [batch(i, v) for i, v in enumerate(index[:2])], signal, device, advance=advance)
    count = sum(p.numel() for p in net.parameters())
    if opt.state or identity(net) != initial or (not mini and count != 30451712):
        raise ValueError("Changed start")
    design = dict(cell=cell, seed=seed, steps=list(steps), initial=initial, parameters=count,
                  device=device, torch=str(torch.__version__), restart=proof, tokens=len(ids)*100,
                  practice=digest([r.inputs() for r in cases]), order=digest(ids), tables=digest(data),
                  metrics=["answer", "helper", "gradient", "answer_overlap", "row_overlap", *metrics])
    if draws is not None:
        design["draws"] = digest(draws[:len(ids)])
    if not single:
        design["omitted"] = list(fold)
    record = dict(design=design, setup_s=clock(device)-begin, rows=[])
    folder.mkdir()
    cursor, trained = 0, 0.
    for step in steps:
        start = clock(device)
        events = [advance(net, opt, batch(i, idx), signal) for i, idx in enumerate(index[cursor:step], cursor)]
        trained += clock(device)-start
        start = clock(device)
        cursor = step
        model = identity(net)
        row = dict(step=step, model=model, train_s=trained,
                   scores=evaluate(net, prepared, device, trace_dependency=not single),
                   interval=torch.stack(events).mean(0).tolist() if events else None)
        if identity(net) != model or any(p.grad is not None for p in net.parameters()):
            raise ValueError("Changed model")
        row.update(probe_s=clock(device)-start, elapsed=clock(device)-begin)
        record["rows"].append(row)
        with (folder/f"step-{step}.json").open("x") as f:
            json.dump(row, f, allow_nan=False, separators=(",", ":"))
        print(cell, step, [(k, r["cells"]["familiar"]["stages"][-1]["exact"],
                            sum(r["cells"]["familiar"]["groups"])) for k, r in row["scores"].items()],
              round(row["elapsed"], 2), flush=True)
    record["peak"] = torch.cuda.max_memory_allocated() if device == "cuda" else None
    start = clock(device)
    state = snapshot(net, opt, design, record, device)
    record["sha256"] = (store(folder/"endpoint.pt", state) if stream is None
                        else stream_checkpoint(state, stream))
    record.update(save_s=clock(device)-start, elapsed=clock(device)-begin)
    with (folder/"run.json").open("x") as f:
        json.dump(record, f, allow_nan=False, separators=(",", ":"))
    return record


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--cell", choices=CELLS, required=True)
    p.add_argument("--device", choices=("cpu", "cuda"), required=True)
    p.add_argument("--checkpoint-fd", type=int)
    a = p.parse_args()
    torch.use_deterministic_algorithms(True)
    if a.device == "cuda":
        if torch.cuda.device_count() != 1:
            raise ValueError("One device required")
        torch.cuda.set_per_process_memory_fraction(.65)
    if a.checkpoint_fd is None:
        run(a.folder, a.cell, a.device)
    else:
        if a.checkpoint_fd < 3:
            p.error("Use a dedicated checkpoint descriptor")
        with os.fdopen(a.checkpoint_fd, "wb") as stream:
            run(a.folder, a.cell, a.device, stream=stream)


if __name__ == "__main__":
    main()
