"""Separate fixed-order diagnostic of changes close to the support-loss switch."""

import argparse
from copy import deepcopy
from dataclasses import asdict
import json
from pathlib import Path

import torch
from torch.nn import functional as F

from sss.records import digest
from sss.suites.ascii_school.structured_teaching import panels
from .dnpa_probe import identity
from .structured_calibration import order, practice_fit
from .structured_delayed import (
    FORK, ROOT, branch_at_fork, check_extension, check_prefix, optimizer, readout, reference,
)
from .structured_locator import extract, selectors
from .structured_probe import behavior, observe
from .structured_smoke import SEED, clock, restart, train
from .structured_teaching import Learner, batch

STEPS = (0, 96, 384, FORK, 769, 772, 784, 832, 896, 960, 1152)
ARMS = ("continue", "loss_only", "restart_taught", "full_ft", "packet_off")


def minibatch(bank, order_ids, step):
    """Gather one update without retaining 1,152 copies of device batches."""
    ids = order_ids[8*step:8*step+8]
    if step < 0 or len(ids) != 8:
        raise ValueError("Incomplete batch")
    index = torch.tensor(ids, device=bank[0].device)
    return tuple(t.index_select(0, index) for t in bank)


def helper_loss(facts, support, matches):
    binary = F.binary_cross_entropy_with_logits(facts[:, :, :2], matches.float(), reduction="none")
    row = F.cross_entropy(facts[:, :, 2], support)
    a, b = binary.mean((0, 1))
    return torch.stack((a, b, row, (a+b)/2+row))


@torch.no_grad()
def practice_losses(net, fixed):
    net.eval()
    rows = []
    for tokens, _, support, matches in fixed:
        rows.append(torch.stack([helper_loss(facts, support, matches)
                                 for _, facts, _, _ in net(tokens)]))
    return torch.stack(rows).mean(0).tolist()


@torch.no_grad()
def features(net, data):
    if net.training:
        raise ValueError("Assessment only")
    result = {}
    for name, (tokens, *_) in data.items():
        parts = []
        for x in tokens.split(8):
            parts.append(torch.stack([net.norm(torch.cat((h[:, 5:-1:4], h[:, -1:]), 1))
                                      for _, _, _, h in net(x)], 1).cpu())
        result[name] = torch.cat(parts)
    return result


def movement(old, new):
    return float((new-old).norm()/old.norm().clamp_min(1e-12))


@torch.no_grad()
def project(trunk, owner, saved, data):
    """Use the trunk's embeddings and normalization. Change only the output weights."""
    if trunk.training or owner.training:
        raise ValueError("Readout requires evaluation mode")
    result = {}
    for name, (tokens, _, support, matches) in data.items():
        rows = []
        for x, cached in zip(tokens.split(8), saved[name].split(8), strict=True):
            h = cached.to(x.device)
            facts = torch.stack([owner.trace(z[:, :-1].contiguous()) for z in h.unbind(1)], 1)
            logits = F.linear(h[:, -1, -1:].contiguous(), owner.token.weight)
            first = logits[:, 0].argmax(-1)
            state = trunk(x, first)[-1][-1]
            stop = F.linear(trunk.norm(state[:, -2:]), owner.token.weight)[:, 1].argmax(-1)
            rows.append((facts.cpu(), torch.stack((first, stop), 1).cpu()))
        facts, answers = map(torch.cat, zip(*rows, strict=True))
        result[name] = dict(outputs=answers, selected=facts[:, :, :, 2].argmax(-1))
        if name == "original":
            losses = [helper_loss(z, support.cpu(), matches.cpu()).tolist() for z in facts.unbind(1)]
    return result, losses


def summarize(pred, data):
    truth = {k: y.cpu() for k, (_, y, *_) in data.items()}
    outputs = {k: v["outputs"] for k, v in pred.items()}
    rows = {k: v["selected"] == data[k][2][:, None].cpu() for k, v in pred.items()}
    hits = {k: (outputs[k] == truth[k]).all(1) for k in truth}
    masks = {k: (v & hits["original"]).int().tolist() for k, v in hits.items()}
    masks["strict"] = torch.stack(list(hits.values())).all(0).int().tolist()
    masks["location"] = torch.stack(list(rows.values())).all(0)[:, -1].int().tolist()
    count = torch.stack(list(rows.values())).all(0).sum(0).tolist()
    return dict(free=behavior(outputs, truth), masks=masks, strict_rows=count,
                rows=rows["original"].sum(0).tolist())


def direct(pred, data):
    truth = {k: y.cpu() for k, (_, y, *_) in data.items()}
    modes = {}
    for k, (x, _, support, matches) in data.items():
        choice = pred[k]["selected"][:, -1]
        picks = selectors(choice, choice, support.cpu(), matches.size(1))
        for name in ("oracle", "wrong", "trace", "shifted", "permuted"):
            if name == "wrong" and (picks[name] == support.cpu()).any():
                raise ValueError("Matched wrong row")
            modes.setdefault(name, {})[k] = extract(x.cpu(), picks[name])
    out = {m: behavior(v, truth) for m, v in modes.items()}
    if out["oracle"]["groups"] != len(truth["original"]):
        raise ValueError("Oracle extraction failed")
    return out


def compare(net, old, stored, data, native, device):
    current = features(net, data)
    old.to(device)
    rows = {}
    for name, trunk, head, h in (("current", net, net, current),
                                 ("old_readout", net, old, current),
                                 ("old_features", old, net, stored)):
        pred, loss = project(trunk, head, h, data)
        rows[name] = summarize(pred, data)
        rows[name]["loss"] = loss
        if name == "current":
            rows[name]["direct"] = direct(pred, data)
    a = rows["current"]
    final = native["stages"][-1]
    if (a["masks"]["strict"] != native["groups"] or a["masks"]["original"] != native["correct"]
            or a["rows"][-1] != native["trace"] or a["strict_rows"][-1] != native["trace_groups"]
            or any(a["free"][k] != final[k] for k in ("exact", "stop", "unique", "groups"))
            or any(final["edits"][k][m] != value for k, e in a["free"]["edits"].items()
                   for m, value in e.items())):
        raise ValueError("Changed diagonal")
    before, now = stored["original"], current["original"]
    rows["movement"] = dict(helper=movement(old.trace.weight.detach(), net.trace.weight.detach()),
                            token=movement(old.token.weight.detach(), net.token.weight.detach()),
                            payload=[movement(x[:, :-1], y[:, :-1]) for x, y in
                                     zip(before.unbind(1), now.unbind(1), strict=True)],
                            prompt=movement(before[:, -1, -1], now[:, -1, -1]))
    old.cpu()
    return rows


def run(branch, device, stream):
    start = clock(device)
    ref = reference(branch)
    pilot = {}
    if branch != "packet_off":
        path = ROOT/"full-tuning"/"runs.jsonl"
        parent, = [r for r in map(json.loads, path.read_bytes().splitlines()) if r["branch"] == branch]
        pilot = {r["step"]: r for r in parent["rows"]}
    groups = panels()
    entries = [g["original"] for g in groups["practice"]]
    val = groups["validation"]
    ids = order(SEED, False, STEPS[-1]//96)
    if (digest(ids[:6144]) != ref["order"]
            or digest([asdict(entries[i]) for i in ids[:6144]]) != ref["practice"]
            or digest([{k: asdict(v) for k, v in g.items()} for g in val]) != ref["validation"]):
        raise ValueError("Data drift")
    torch.manual_seed(SEED)
    net = Learner(True).to(device)
    net.taught = branch != "packet_off"
    opt = optimizer(net)
    bank = batch(entries, device)
    data = {k: batch([g[k] for g in val], device) for k in val[0]}
    fixed = [minibatch(bank, ids, step) for step in range(96)]
    proof = restart(net, opt, fixed, device)
    if (identity(net) != ref["initial"] or opt.state or proof != ref["restart"]
            or sum(p.numel() for p in net.parameters()) != ref["parameters"]):
        raise ValueError("Initialization mismatch")
    info = dict(branch=branch, seed=SEED, steps=STEPS, order=digest(ids), restart=proof,
                initial=ref["initial"], validation=ref["validation"], parameters=ref["parameters"],
                torch=str(torch.__version__), practice=ref["practice"])
    print(json.dumps(info), file=stream, flush=True)
    cursor, trained, events = 0, 0., []
    for i, step in enumerate(STEPS):
        if cursor == FORK:
            opt = branch_at_fork(net, opt, branch)
        begin = clock(device)
        interval = [train(net, opt, minibatch(bank, ids, j)) for j in range(cursor, step)]
        trained += clock(device)-begin
        events.extend(interval)
        net.eval()
        opt.zero_grad(set_to_none=True)
        state = identity(net)
        row = observe(net, val, device)
        count, strict = readout(net, val, device)
        row.update(step=step, model=state, train_s=trained, fit=sum(practice_fit(net, fixed)),
                   trace=count, trace_groups=strict, taught=net.taught,
                   interval=torch.stack(interval).mean(0).tolist() if interval else None,
                   practice=torch.stack(events).mean(0).tolist() if events else None)
        if step <= FORK:
            check_prefix(row, ref["rows"][i])
            events.clear()
        if pilot and step in (FORK, STEPS[-1]):
            check_extension(row, pilot[step])
        if step == FORK:
            old = deepcopy(net).eval().requires_grad_(False).cpu()
            stored = features(net, data)
            pin = state
        if step >= FORK:
            row["fixed_loss"] = practice_losses(net, fixed)
            row["cross"] = compare(net, old, stored, data, row, device)
            if identity(old) != pin:
                raise ValueError("Frozen reference changed")
        if identity(net) != state:
            raise ValueError("Probe mutated model")
        row.update(elapsed=clock(device)-start,
                   peak=torch.cuda.max_memory_allocated() if device == "cuda" else None)
        print(json.dumps(row, separators=(",", ":"), allow_nan=False), file=stream, flush=True)
        print(branch, step, "fit", row["fit"], "location", strict, "groups", sum(row["groups"]), flush=True)
        cursor = step


def main():
    p = argparse.ArgumentParser()
    p.add_argument("dest", type=Path)
    p.add_argument("branch", choices=ARMS)
    p.add_argument("--device", choices=("cpu", "cuda"), required=True)
    a = p.parse_args()
    torch.use_deterministic_algorithms(True)
    if a.device == "cuda":
        if torch.cuda.device_count() != 1:
            raise ValueError("Expected one GPU")
        torch.cuda.set_per_process_memory_fraction(.035)
    with a.dest.open("x") as f:
        run(a.branch, a.device, f)


if __name__ == "__main__":
    main()
