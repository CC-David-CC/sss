"""30M explicit readers. Only practice originals reach the optimizer."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path

import torch
from torch.nn import functional as F

from sss.evidence_controls import score_groups
from sss.records import digest
from sss.suites.ascii_school.reader_transfer import (
    CAUSAL, NUISANCE, SEEDS, STEPS, VARIANTS, controls, panel, schedule, single,
)
from sss.suites.ascii_school.structured_teaching import MASK, STOP
from .dnpa_probe import identity
from .structured_delayed import optimizer
from .structured_horizon import snapshot, store
from .structured_smoke import clock, restart, train
from .structured_teaching import Learner, batch

WIDTH = len(VARIANTS)
CELLS = tuple(f"{arch}_{mode}" for mode in ("copy", "on", "off") for arch in ("sequence", "packet"))


@torch.no_grad()
def decode(net, x, patch=None):
    first = net(x, patch=patch)[-1][0][:, 0].argmax(-1)
    stop = net(x, first, patch=patch)[-1][0][:, 1].argmax(-1)
    return torch.stack((first, stop), 1)


def trace(net, x, y, support):
    stages = net(x)
    # Final answer credit to both record states before the final block pair.
    loss = F.cross_entropy(stages[-1][0][:, 0], y[:, 0], reduction="sum")
    grad, = torch.autograd.grad(loss, stages[-2][-1])
    with torch.no_grad():
        credit = grad[:, 5:10:4].norm(dim=-1)
        idx = torch.stack((support, 1-support), 1)
        out = {"credit": credit.gather(1, idx)}
        score = torch.stack([s[0][:, 0] for s in stages], 1)
        first = score.argmax(-1)
        stops = torch.stack([net(x, first[:, i])[i][0][:, 1].argmax(-1)
                             for i in range(len(stages))], 1)
        out.update(outputs=torch.stack((first, stops), 2), logits=score,
                   state=torch.stack([s[-1][:, -1] for s in stages], 1),
                   route=torch.stack([s[2] for s in stages], 1),
                   helper=torch.stack([s[1][:, :, 2].argmax(-1) for s in stages], 1))
        masked = x.clone()
        masked[:, 5:10:4] = MASK
        swapped = x.clone()
        swapped[:, 5:10:4] = x[:, [9, 5]]
        right = F.one_hot(support, 2).float()
        out.update(mask=decode(net, masked), exchange=decode(net, swapped),
                   oracle=decode(net, x, right), wrong=decode(net, x, 1-right))
        return {k: v.cpu() for k, v in out.items()}


def score(y, outputs):
    def pack(t):
        return [[bytes(pair) for pair in row] for row in t.tolist()]

    common = score_groups(pack(y), pack(outputs),
                          relevant=[(0, VARIANTS.index(k)) for k in CAUSAL],
                          nuisance=[(0, VARIANTS.index(k)) for k in NUISANCE])
    hits = (outputs == y).all(-1)
    flips = (outputs != outputs[:, :1]).any(-1)
    edits = {k: dict(both=int((hits[:, 0] & hits[:, j]).sum()), flips=int(flips[:, j].sum()),
                     correct=int(hits[:, j].sum())) for j, k in enumerate(VARIANTS) if j}
    strict = hits.all(1)
    if int(strict.sum()) != common["complete"]:
        raise ValueError("Group count mismatch")
    return dict(exact=int(hits[:, 0].sum()), strict=int(strict.sum()), edits=edits, common=common,
                stop=int((outputs[:, 0, 1] == STOP).sum())), strict.int().tolist()


def summarize(data, y, support):
    stages = []
    for i in range(data["outputs"].size(2)):
        row, strict = score(y, data["outputs"][:, :, i])
        logits = data["logits"][:, :, i]
        state, route = data["state"][:, :, i], data["route"][:, :, i]
        row.update(top=int((route[:, 0].argmax(-1) == support[:, 0]).sum()),
                   location=int((data["helper"][:, 0, i] == support[:, 0]).sum()),
                   loss=float(F.cross_entropy(logits[:, 0], y[:, 0, 0])))
        for j, k in enumerate(VARIANTS[1:], 1):
            other = route[:, j].flip(1) if k == "order" else route[:, j]
            edit = row["edits"][k]
            edit.update(state=float((state[:, 0]-state[:, j]).norm(dim=1).mean()),
                        route=float((route[:, 0]-other).abs().sum(1).mean()),
                        logits=float((logits[:, 0]-logits[:, j]).norm(dim=1).mean()))
            if k in CAUSAL:
                ids = y[:, [0, j], 0]
                a, b = (logits[:, z].gather(1, ids) for z in (0, j))
                before, after = a[:, 0]-a[:, 1], b[:, 1]-b[:, 0]
                edit.update(before=float(before.mean()), after=float(after.mean()),
                            directional=int(((before > 0) & (after > 0)).sum()))
        stages.append(row)
    patches = {k: score(y, data[k])[0] for k in ("mask", "exchange", "oracle", "wrong")}
    return dict(stages=stages, patches=patches, credit=data["credit"].mean(0).tolist(), groups=strict)


def evaluate(net, groups, device, copy=False):
    net.eval()
    examples = [g[k] for g in groups for k in VARIANTS]
    fingerprint = digest([e.tokens() for e in examples])
    if copy:
        examples = [single(e) for e in examples]
    x, y, support, _ = batch(examples, device)
    if copy:
        pred = torch.cat([decode(net, part) for part in x.split(64)])
        row, strict = score(y.cpu().view(-1, WIDTH, 2), pred.cpu().view(-1, WIDTH, 2))
        result = dict(stages=[row], groups=strict)
    else:
        parts = [trace(net, *args) for args in zip(*(v.split(64) for v in (x, y, support)), strict=True)]
        data = {k: torch.cat([p[k] for p in parts]).unflatten(0, (-1, WIDTH)) for k in parts[0]}
        result = summarize(data, y.cpu().view(-1, WIDTH, 2), support.cpu().view(-1, WIDTH))
    result.update(panel=fingerprint, controls=controls(groups))
    return result


@torch.no_grad()
def fit_count(net, examples, device):
    net.eval()
    x, y, *_ = batch(examples, device)
    outputs = torch.cat([decode(net, a) for a in x.split(64)])
    return int((outputs == y).all(1).sum())


def run(folder, seed, cell, device, mini=False):
    start = clock(device)
    if seed not in (7410, *SEEDS) or cell not in CELLS:
        raise ValueError("Unknown design")
    arch, mode = cell.split("_")
    smoke, copy = seed == 7410, mode == "copy"
    if smoke and mode != "on":
        raise ValueError("Only taught validation smoke")
    if mini and not smoke:
        raise ValueError("No miniature confirmation")
    folder.mkdir()
    steps = (0, 2) if mini else STEPS[:3] if smoke or copy else STEPS
    practice = panel("practice")
    if copy:
        practice = [single(e) for e in practice]
    ids = schedule(seed, steps[-1])
    bank = batch(practice, device)
    batches = list(zip(*(t[ids].split(8) for t in bank), strict=True))
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    torch.manual_seed(seed)
    net = Learner(arch == "packet", *((32, 64, 4, 4) if mini else ())).to(device)
    net.taught = mode == "on"
    opt = optimizer(net)
    init = identity(net)
    checked = restart(net, opt, batches, device)
    params = sum(p.numel() for p in net.parameters())
    if identity(net) != init or opt.state or (not mini and params != 30451712):
        raise ValueError("Invalid starting state")
    design = dict(seed=seed, cell=cell, parameters=params, initial=init, steps=list(steps),
                  practice=digest([asdict(e) for e in practice]), order=digest(ids),
                  torch=str(torch.__version__), restart=checked, device=device,
                  tokens=(8 if copy else 12)*len(ids), targets=2*len(ids))
    record = dict(design=design, rows=[])
    trained = 0.
    cursor = 0
    for step in steps:
        begin = clock(device)
        events = [train(net, opt, b) for b in batches[cursor:step]]
        trained += clock(device)-begin
        cursor = step
        begin = clock(device)
        opt.zero_grad(set_to_none=True)
        pin = identity(net)
        row = dict(model=pin, step=step, train_s=trained, fit=fit_count(net, practice, device),
                   practice=torch.stack(events).mean(0).tolist() if events else None)
        for split in ("validation", "confirmation"):
            if split == "confirmation" and (smoke or step < (96 if copy else 576)):
                continue
            row[split] = {}
            for name, novel in (("pairs", False), ("atoms", True)):
                groups = panel(split, novel)
                row[split][name] = evaluate(net, groups[:8] if mini else groups, device, copy)
        if identity(net) != pin or any(p.grad is not None for p in net.parameters()):
            raise ValueError("Changed assessment state")
        row.update(probe_s=clock(device)-begin, elapsed=clock(device)-start)
        record["rows"].append(row)
        with (folder/f"step-{step}.json").open("x") as f:
            json.dump(row, f, allow_nan=False, separators=(",", ":"))
        print(seed, cell, step, "fit", row["fit"], "validation strict",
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
    p.add_argument("--seed", type=int, choices=(7410, *SEEDS), required=True)
    p.add_argument("--cell", choices=CELLS, required=True)
    a = p.parse_args()
    torch.use_deterministic_algorithms(True)
    if a.device == "cuda":
        if torch.cuda.device_count() != 1:
            raise ValueError("Expected one GPU")
        torch.cuda.set_per_process_memory_fraction(.65)
    run(a.folder, a.seed, a.cell, a.device)


if __name__ == "__main__":
    main()
