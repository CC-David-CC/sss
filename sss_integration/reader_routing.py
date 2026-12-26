"""Test a substituted request generator only with an eligible, immutable reader."""

import argparse
import json
from pathlib import Path

import torch
from torch import nn

from sss.evidence_controls import score_groups
from sss.records import digest
from sss.suites.ascii_school.reader_routing import (
    CHANGE, EDITS, PRESERVE, ROUTERS, cases, practice, route,
)
from sss.suites.ascii_school.reader_transfer import SEEDS
from .dnpa_probe import identity
from .reader_interface import load_reader
from .reader_transfer import CELLS, decode, trace
from .structured_locator import extract
from .structured_smoke import clock
from .structured_teaching import batch


def admission(run, copy):
    d, control = run["design"], copy["design"]
    if (d["seed"] != control["seed"] or d["initial"] != control["initial"]
            or control["cell"] != d["cell"].split("_")[0]+"_copy"):
        raise ValueError("Unmatched control")
    if [r["step"] for r in run["rows"][-2:]] != [576, 1152] or copy["rows"][-1]["step"] != 96:
        raise ValueError("Missing paired readings")
    a, b = (r["confirmation"]["pairs"] for r in run["rows"][-2:])
    for point in (a, b):
        bits = point["groups"]
        if (len(bits) != 192 or not set(bits) <= {0, 1} or sum(bits) != point["stages"][-1]["strict"]):
            raise ValueError("Wrong pass mask")
    retained = sum(i and j for i, j in zip(a["groups"], b["groups"], strict=True))
    positive = copy["rows"][-1]["confirmation"]["pairs"]["stages"][-1]["exact"]
    worst = max(pt["patches"][k]["strict"] for pt in (a, b) for k in ("mask", "exchange"))
    return dict(retained=retained, positive=positive, negative=worst,
                eligible=min(retained, positive)*100 >= 95*192 and worst*100 <= 5*192)


def learn(seed):
    start = clock("cpu")
    torch.manual_seed(seed)
    net = nn.Sequential(nn.Linear(2, 16), nn.Tanh(), nn.Linear(16, 2))
    opt = torch.optim.AdamW(net.parameters(), lr=.03, betas=(.9, .95), weight_decay=.01, foreach=False)
    x, y = zip(*practice(), strict=True)
    x, y = torch.tensor(x).float(), torch.tensor(y)
    losses = []
    for _ in range(128):
        opt.zero_grad(set_to_none=True)
        loss = nn.functional.cross_entropy(net(x), y)
        losses.append(float(loss.detach()))
        loss.backward()
        opt.step()
    with torch.no_grad():
        pred = net(x)
    return dict(first=losses[0], last=float(nn.functional.cross_entropy(pred, y)),
                table=pred.argmax(1).tolist(), params=sum(p.numel() for p in net.parameters()),
                hash=identity(net), train_s=clock("cpu")-start)


def score(truth, generated):
    def pack(data):
        return [[bytes(v) for v in row] for row in data.view(-1, len(EDITS), 2).tolist()]
    return score_groups(pack(truth), pack(generated),
                        relevant=[(0, EDITS.index(n)) for n in CHANGE],
                        nuisance=[(0, EDITS.index(n)) for n in PRESERVE])


def diagnostics(data, truth, target, stage):
    logits = data["logits"][:, :, stage]
    state, weights = data["state"][:, :, stage], data["route"][:, :, stage]
    out = score(truth, data["outputs"][:, :, stage].contiguous())
    out["top"] = int((weights[:, 0].argmax(1) == target[:, 0]).sum())
    out["edits"] = {}
    for j, name in enumerate(EDITS[1:], 1):
        aligned = weights[:, j].flip(1) if name == "order" else weights[:, j]
        change = dict(route=float((weights[:, 0]-aligned).abs().sum(1).mean()),
                      state=float((state[:, 0]-state[:, j]).norm(dim=-1).mean()),
                      logits=float((logits[:, 0]-logits[:, j]).norm(dim=-1).mean()))
        if name in CHANGE:
            ids = truth[:, [0, j], 0]
            before, after = [logits[:, u].gather(1, ids) for u in (0, j)]
            change.update(before=float((before[:, 0]-before[:, 1]).mean()),
                          after=float((after[:, 1]-after[:, 0]).mean()))
        out["edits"][name] = change
    return out


def evaluate(net, entries, paths, device):
    if net.training or any(p.requires_grad or p.grad is not None for p in net.parameters()):
        raise ValueError("Reader must be frozen")
    pin = identity(net)
    natural, y, support, _ = batch(entries, device)
    gold = y.cpu().view(-1, len(EDITS), 2)
    reference = support.cpu().view(-1, len(EDITS))
    result = {}
    for name in ROUTERS:
        start = clock(device)
        x = natural.clone()
        x[:, 0] = torch.tensor(paths[name], device=device)
        if name == "oracle" and not torch.equal(x, natural):
            raise ValueError("Wrong composed oracle")
        routed = (support+(x[:, 0] != natural[:, 0]).long()) % 2
        direct = extract(x.cpu(), routed.cpu())
        route_s = clock(device)-start
        then = clock(device)
        free = torch.cat([decode(net, part) for part in x.split(64)])
        generation_s = clock(device)-then
        # Gradients for state diagnostics start at the embedding output.
        # No gradient or update is allowed on any parameter of the reader.
        hook = net.token.register_forward_hook(lambda m, args, z: z.requires_grad_(True))
        then = clock(device)
        try:
            parts = [trace(net, *args) for args in zip(
                x.split(64), y.split(64), support.split(64), strict=True)]
        finally:
            hook.remove()
        probe_s = clock(device)-then
        data = {k: torch.cat([p[k] for p in parts]).unflatten(0, (-1, len(EDITS))) for k in parts[0]}
        answered = data["outputs"][:, :, -1].contiguous()
        if not torch.equal(free.cpu(), answered.flatten(0, 1)):
            raise ValueError("Diagnostic changed free generation")
        stages = [diagnostics(data, gold, reference, j) for j in range(data["outputs"].size(2))]
        if identity(net) != pin or any(p.grad is not None for p in net.parameters()):
            raise ValueError("Reader changed")
        same = routed == support
        row = dict(reader=pin, route=int(same.sum()), total=len(x), direct=score(gold, direct),
                   patches={k: score(gold, data[k]) for k in ("oracle", "wrong")},
                   stages=stages, credit=data["credit"].mean(0).tolist(),
                   route_s=route_s, generation_s=generation_s, probe_s=probe_s,
                   elapsed=clock(device)-start)
        if row["route"] != row["direct"]["exact"]:
            raise ValueError("Wrong side accounting")
        if name == "oracle":
            original = answered
        if name == "synthesis" and not torch.equal(original, answered):
            raise ValueError("Different synthesized response")
        result[name] = row
    return result


def run(root, cell, device):
    checks = {}
    copy = cell.split("_")[0]+"_copy"
    for seed in SEEDS:
        _, main = load_reader(root, seed, cell, "cpu")
        _, positive = load_reader(root, seed, copy, "cpu")
        checks[seed] = admission(main, positive)
    record = dict(cell=cell, admission=checks, results=[])
    if not all(v["eligible"] for v in checks.values()):
        return record
    groups = cases()
    entries = [g[k][1] for g in groups for k in EDITS]
    record.update(panel=digest([(cmd, e.tokens()) for g in groups for cmd, e in g.values()]),
                  distinct=len({e.tokens() for e in entries}))
    for seed in SEEDS:
        net, report = load_reader(root, seed, cell, device)
        controller = learn(seed)
        begin = clock("cpu")
        paths = route(groups, controller["table"])
        build_s = clock("cpu")-begin
        result = evaluate(net, entries, paths, device)
        record["results"].append(dict(seed=seed, checkpoint=report["sha256"], controller=controller,
                                      build_s=build_s, routes=result))
    return record


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("dest", type=Path)
    p.add_argument("--cell", choices=CELLS[2:], required=True)
    p.add_argument("--device", choices=("cpu", "cuda"), required=True)
    args = p.parse_args()
    torch.use_deterministic_algorithms(True)
    if args.device == "cuda":
        if torch.cuda.device_count() != 1:
            raise ValueError("Expected one GPU")
        torch.cuda.set_per_process_memory_fraction(.65)
    with args.dest.open("x") as f:
        json.dump(run(args.root, args.cell, args.device), f, allow_nan=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
