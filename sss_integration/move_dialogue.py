"""Controlled conversation after pretraining. Raw per-family flags stay private."""

import argparse
import json
from pathlib import Path
from time import monotonic

import torch
from torch.nn import functional as F

from sss.records import digest, file_sha256
from sss.suites.ascii_school.move_dialogue import (
    ARMS, KINDS, LONG, PIVOT, STEPS, VOCAB, source, stream, weight,
)
from .story_dialogue import TextModel, adam, amp, boundary_ids, save, update


def losses(net, data):
    logits = net(data[:, :-1])
    answer = F.cross_entropy(logits[:, 39:44].flatten(0, 1), data[:, 40:45].flatten())
    reason = F.cross_entropy(logits[:, 48:].flatten(0, 1), data[:, 49:].flatten())
    return answer, reason


def exact(net, data):
    # A whole greedy string is right iff each next-token argmax on that gold prefix is right.
    logits = net(data[:, :-1])
    answer = (logits[:, 39:44].argmax(-1) == data[:, 40:45]).all(1)
    why = (logits[:, 48:].argmax(-1) == data[:, 49:]).all(1)
    return answer, answer & why


def generate(net, data, end=45):
    """A fixed token budget per turn. Early, late and missing stops all fail."""
    current = data[:, :40]
    for j in range(40, end):
        if 45 <= j < 49:
            token = data[:, j]
        else:
            token = net(current, last=True).argmax(-1)
        current = torch.cat([current, token[:, None]], 1)
    return current


def summarize(correct):
    mask = correct.reshape(-1, len(KINDS))
    return dict(original=int(mask[:, 0].sum()), items=int(mask.sum()),
                groups=int(mask.all(1).sum()), flags=mask.all(1).int().tolist(),
                paired={k: int((mask[:, 0] & mask[:, i]).sum()) for i, k in enumerate(KINDS[1:], 1)})


@torch.no_grad()
def measure(net, practice, val, device, probe):
    net.eval()
    with amp(device):
        fit = [exact(net, x) for x in practice.split(96)]
        train_a, train_pair = [int(torch.cat(x).sum()) for x in zip(*fit, strict=True)]
        flat = val.flatten(0, 1)
        generated = generate(net, flat, 62)
        correct = (generated[:, 40:45] == flat[:, 40:45]).all(1)
        why = (generated[:, 49:] == flat[:, 49:]).all(1)
        row = dict(fit=train_a, fit_joint=train_pair, answer=summarize(correct),
                   why=summarize(why), joint=summarize(correct & why))
        responses = generated[:, 40:45].reshape(*val.shape[:2], 5)
        row["flips"] = {k: int((responses[:, i] != responses[:, 0]).any(1).sum())
                        for i, k in enumerate(KINDS[1:], 1)}
        if probe:
            row["controls"] = {}
            for label in ("no_facts", "permuted"):
                erased = flat.clone()
                if label == "no_facts":
                    erased[:, :32] = VOCAB["."]
                else:
                    erased[:, :32] = flat[:, :32].roll(len(KINDS), 0)
                a, both = exact(net, erased)
                row["controls"][label] = [summarize(t)["groups"] for t in (a, both)]
    net.train()
    return row


def recover(directory, head, net, opt, device):
    """Resume the exact short endpoint, keeping the optimizer and the next batch."""
    import hashlib
    path = directory/"step-1152.pt"
    raw = (directory/"metrics.jsonl").read_bytes()
    old, *rows = map(json.loads, raw.splitlines())
    if (old != json.loads(json.dumps(dict(head, schedule=STEPS))) or
            [r["step"] for r in rows] != list(STEPS) or file_sha256(path) != rows[-1]["checkpoint"]):
        raise ValueError("Different short path")
    state = torch.load(path, map_location="cpu", weights_only=True)
    if state["step"] != 1152 or json.loads(json.dumps(state["head"])) != old:
        raise ValueError("Wrong endpoint")
    net.load_state_dict(state["net"])
    opt.load_state_dict(state["opt"])
    torch.set_rng_state(state["rng"])
    if not opt.state:
        raise ValueError("Missing optimizer history")
    return rows[-1], hashlib.sha256(raw).hexdigest()


def run(data, path, out, arm, device, extend=False, resume=None):
    start = monotonic()
    parent = torch.load(path, map_location="cpu", weights_only=True)
    info = parent["info"]
    if (parent["stage"] != "dialogue" or parent["step"] != info["limits"][1] or
            info["lexicon"] != file_sha256(data/"lex.json")):
        raise ValueError("Wrong dialogue parent")
    packet = info["model"] == "packet"
    seed = info["seed"]
    practice, val, splits = source()
    practice = torch.tensor(practice, device=device)
    val = torch.tensor(val, device=device)
    torch.manual_seed(seed)
    net = TextModel(packet, boundary_ids(data))
    net.load_state_dict(parent["net"])
    net.to(device)
    del parent
    # A common fresh optimizer begins the fixed task. Only reset switches twice.
    opt = adam(net, .0002)
    steps = LONG if extend else STEPS
    epochs = stream(seed, steps[-1])
    index = torch.tensor(epochs, device=device).view(-1, 8)
    head = dict(info, arm=arm, schedule=steps, parent=file_sha256(path), panels=splits,
                order=digest(epochs[:12]))
    prior = None
    if resume is not None:
        if not extend:
            raise ValueError("Use --extend to resume")
        prior, head["prior_sha"] = recover(resume, head, net, opt, device)
        steps = (1152,)+LONG[len(STEPS):]
    out.mkdir(mode=0o700)
    with (out/"metrics.jsonl").open("x") as handle:
        print(json.dumps(head), file=handle, flush=True)
        cursor = 1152 if prior else 0
        for point in steps:
            history = []
            for j in range(cursor, point):
                if arm == "reset" and j == PIVOT:
                    opt = adam(net, .0002)
                alpha = weight(arm, j+1)
                with amp(device):
                    a, b = losses(net, practice.index_select(0, index[j]))
                update(net, opt, a+alpha*b)
                history.append(torch.stack([a.detach(), b.detach()]))
            row = measure(net, practice, val, device, point in (PIVOT, 1152, steps[-1]) or point > 1152)
            if prior and point == 1152 and any(prior[k] != v for k, v in row.items()):
                raise ValueError("Continuation failed to reproduce the parent")
            row.update(step=point, explanation_weight=weight(arm, point) if point else 0.,
                       losses=torch.stack(history).mean(0).tolist() if history else None)
            if point in (PIVOT, 1152, steps[-1]) or point and point % 8192 == 0:
                row["checkpoint"] = save(out/f"step-{point}.pt", dict(net=net.state_dict(),
                    opt=opt.state_dict(), step=point, head=head, rng=torch.get_rng_state()))
            row["elapsed"] = monotonic()-start
            row["peak"] = torch.cuda.max_memory_allocated() if device == "cuda" else None
            print(json.dumps(row, allow_nan=False), file=handle, flush=True)
            print(info["model"], arm, point, "fit", row["fit"], "valid", row["answer"]["groups"],
                  "both", row["joint"]["groups"], "seconds", round(row["elapsed"], 2), flush=True)
            cursor = point


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("data", type=Path)
    p.add_argument("path", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("arm", choices=ARMS)
    p.add_argument("--extend", action="store_true")
    p.add_argument("--device", required=True, choices=("cuda", "cpu"))
    p.add_argument("--resume", type=Path)
    args = p.parse_args()
    if args.device == "cuda":
        if torch.cuda.device_count() != 1:
            raise ValueError("One GPU per run")
        torch.cuda.set_per_process_memory_fraction(.75)
    run(args.data, args.path, args.out, args.arm, args.device, args.extend, args.resume)
