"""Cross copy-only symbol exposure with selection, architecture and teaching."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.reader_ports import CURRICULA, SEEDS, STEPS, controls, panels, practice, schedule
from sss.suites.ascii_school.reader_transfer import VARIANTS
from sss.suites.ascii_school.structured_teaching import STOP
from .dnpa_probe import identity
from .reader_transfer import CELLS, WIDTH, decode, fit_count, score, summarize, trace
from .structured_delayed import optimizer
from .structured_horizon import snapshot, store
from .structured_smoke import clock, restart, train
from .structured_teaching import Learner, batch


def evaluate(net, groups, device):
    net.eval()
    examples = [g[k] for g in groups for k in VARIANTS]
    x, y, support, _ = batch(examples, device)
    parts = [trace(net, *args) for args in zip(*(v.split(64) for v in (x, y, support)), strict=True)]
    data = {k: torch.cat([p[k] for p in parts]).unflatten(0, (-1, WIDTH)) for k in parts[0]}
    gold = y.cpu().view(-1, WIDTH, 2)
    targets = support.cpu().view(-1, WIDTH)
    result = summarize(data, gold, targets)
    values = x[:, 5:10:4].cpu().reshape(-1, WIDTH, 2)
    copied = torch.cat((x[:, :2], x[:, 2:10].reshape(-1, 2, 4)[
        torch.arange(len(x), device=device), support], x[:, -1:]), 1)
    generated = torch.cat([decode(net, chunk) for chunk in copied.split(64)])
    result["copy"] = score(gold, generated.cpu().view(-1, WIDTH, 2))[0]
    result["direct"] = {}
    for method, idx in (("oracle", targets), ("wrong", 1-targets),
                        ("helper", data["helper"][:, :, -1]), ("native", data["route"][:, :, -1].argmax(-1))):
        payload = values.gather(-1, idx.unsqueeze(-1)).squeeze(-1)
        outputs = torch.stack((payload, torch.full_like(payload, STOP)), -1)
        result["direct"][method] = score(gold, outputs)[0]
    if result["direct"]["oracle"]["strict"] != len(groups) or result["direct"]["wrong"]["exact"]:
        raise ValueError("Incorrect extraction controls")
    result.update(panel=digest([e.tokens() for e in examples]), controls=controls(groups))
    return result


def run(folder, seed, cell, curriculum, device, mini=False):
    start = clock(device)
    smoke = seed == 7510
    if cell not in CELLS[2:] or (smoke and not cell.endswith("_on")) or (mini and not smoke):
        raise ValueError("Wrong ports design")
    steps = (0, 4) if mini else STEPS[:2] if smoke else STEPS
    banks = practice(seed, curriculum)
    ids = schedule(seed, 1 if smoke else 24)[:steps[-1]]
    arrays = [batch(examples, device) for examples in banks]
    batches = [tuple(t[indices] for t in arrays[k]) for k, indices in ids]
    folder.mkdir()
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    torch.manual_seed(seed)
    net = Learner(cell.startswith("packet"), *((32, 64, 4, 4) if mini else ())).to(device)
    net.taught = cell.endswith("_on")
    opt = optimizer(net)
    init = identity(net)
    proof = restart(net, opt, batches, device)
    count = sum(p.numel() for p in net.parameters())
    if identity(net) != init or opt.state or (not mini and count != 30451712):
        raise ValueError("Invalid start")
    design = dict(seed=seed, cell=cell, curriculum=curriculum, parameters=count, initial=init,
                  steps=list(steps), practice=[digest([asdict(e) for e in bank]) for bank in banks],
                  order=digest(ids), torch=str(torch.__version__), restart=proof, device=device,
                  tokens=sum(8*(8 if k else 12) for k, _ in ids), targets=16*len(ids))
    record = dict(design=design, rows=[])
    trained, cursor = 0., 0
    for step in steps:
        begin = clock(device)
        events = [[], []]
        for j in range(cursor, step):
            events[ids[j][0]].append(train(net, opt, batches[j]))
        trained += clock(device)-begin
        cursor = step
        begin = clock(device)
        opt.zero_grad(set_to_none=True)
        pin = identity(net)
        row = dict(model=pin, step=step, train_s=trained,
                   fit=[fit_count(net, examples, device) for examples in banks],
                   practice=[torch.stack(e).mean(0).tolist() if e else None for e in events])
        for split in ("validation", "confirmation"):
            if split == "confirmation" and (smoke or step < STEPS[-2]):
                continue
            row[split] = {k: evaluate(net, g[:8] if mini else g, device) for k, g in panels(seed, split).items()}
        if identity(net) != pin or any(p.grad is not None for p in net.parameters()):
            raise ValueError("Changed model during assessment")
        row.update(probe_s=clock(device)-begin, elapsed=clock(device)-start)
        record["rows"].append(row)
        with (folder/f"step-{step}.json").open("x") as f:
            json.dump(row, f, allow_nan=False, separators=(",", ":"))
        print(seed, cell, curriculum, step, row["fit"], "validation strict",
              *(sum(v["groups"]) for v in row["validation"].values()), round(row["elapsed"], 2), flush=True)
    record["peak"] = torch.cuda.max_memory_allocated() if device == "cuda" else None
    begin = clock(device)
    record["sha256"] = store(folder/"endpoint.pt", snapshot(net, opt, design, record, device))
    record.update(save_s=clock(device)-begin, elapsed=clock(device)-start)
    with (folder/"run.json").open("x") as f:
        json.dump(record, f, allow_nan=False, separators=(",", ":"))
    return record


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--device", choices=("cuda", "cpu"), required=True)
    p.add_argument("--seed", type=int, choices=(7510, *SEEDS), required=True)
    p.add_argument("--cell", choices=CELLS[2:], required=True)
    p.add_argument("--curriculum", choices=CURRICULA, required=True)
    a = p.parse_args()
    torch.use_deterministic_algorithms(True)
    if a.device == "cuda":
        if torch.cuda.device_count() != 1:
            raise ValueError("Expected one GPU")
        torch.cuda.set_per_process_memory_fraction(.65)
    run(**vars(a))


if __name__ == "__main__":
    main()
