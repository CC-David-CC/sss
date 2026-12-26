"""Train the same 30M packet or sequence model from its initial or dialogue weights."""

import argparse
import json
from pathlib import Path
import time

import torch
from torch.nn import functional as F

from sss.records import digest, file_sha256
from sss.suites.ascii_school.move_dialogue import VOCAB
from sss.suites.ascii_school.number_stories import SKILLS, READINGS, bank, order
from .arithmetic_probe import load_model
from .story_dialogue import N, adam, amp, save, update, windows
from .story_dialogue_corpus import encode


def pack(rows, vocab, device, condition="clean"):
    prefix = [[VOCAB["<user>"], *encode(q.encode(), vocab)[:-1], VOCAB["<bot>"]] for q, _ in rows]
    if condition == "blind":
        prefix = [[VOCAB["<user>"], VOCAB["<bot>"]] for _ in prefix]
    elif condition == "pilot_shift":
        prefix = prefix[-1:]+prefix[:-1]
    elif condition == "shuffled":
        if len(rows) % 48:
            raise ValueError("Expected full panels")
        prefix = [prefix[i-i%48+(i-8)%48] for i in range(len(rows))]
    elif condition != "clean":
        raise ValueError("Unknown condition")
    inputs, targets = [], []
    for p, (_, a) in zip(prefix, rows, strict=True):
        t = encode(a.encode(), vocab)[:-1]+[VOCAB["<end>"]]
        inputs.append(p+t[:-1])
        targets.append([-100]*(len(p)-1)+t)
    length = max(map(len, inputs))
    if length > 256:
        raise ValueError("Example out of range")

    def tensor(rows, pad):
        return torch.tensor([row+[pad]*(length-len(row)) for row in rows], device=device)

    return tensor(inputs, VOCAB["<end>"]), tensor(targets, -100)


def checks(logits, target):
    # Under a causal mask, a complete greedy match requires every gold prefix to agree.
    return ((target == -100) | (logits.argmax(-1) == target)).all(-1)


def text_windows(data, part, seed, total, valid=False):
    import numpy as np
    arr, idx = windows(data/(part+"-val" if valid else part), total if valid else READINGS[-1], seed)
    start = idx[:total, 0]*256
    return torch.from_numpy(arr[start[:, None]+np.arange(129)].astype(np.int64))


def lm(net, text):
    from sss.suites.ascii_school.move_dialogue import WORDS
    x = text[:, :-1]
    target = text[:, 1:].masked_fill(x == len(WORDS), -100)
    return F.cross_entropy(net(x).flatten(0, 1), target.flatten())


def report(hits):
    res = hits.reshape(len(SKILLS), 48)
    return dict(scores=dict(zip(SKILLS, res.sum(-1).tolist(), strict=True)),
                pairs={k: int(v.reshape(12, 4).all(1).sum()) for k, v in zip(SKILLS[:3], res[:3], strict=True)},
                digits=bool(res[0, 0]), words=bool(res[1, 0]))


@torch.no_grad()
def measure(net, probes, text, device, extended):
    net.eval()
    result = {}
    with amp(device):
        for name, (x, y) in probes.items():
            if not extended and name in ("shuffled", "blind", "practice"):
                continue
            correct = torch.cat([checks(net(a), b) for a, b in zip(x.split(24), y.split(24), strict=True)])
            result[name] = report(correct) if name != "practice" else correct.reshape(6, 48).sum(1).tolist()
        if extended:
            result["language_nll"] = {k: float(lm(net, v)) for k, v in text.items()}
    net.train()
    return result


def run(args):
    data, root, device = args.data, args.out, args.device
    if device == "cuda":
        if torch.cuda.device_count() != 1 or not torch.cuda.is_bf16_supported():
            raise ValueError("Expected one BF16 device")
        torch.cuda.set_per_process_memory_fraction(.72)
    seed = args.seed
    torch.manual_seed(seed)
    net, vocab = load_model(data, args.source, args.sha256)
    parent = torch.load(args.source, weights_only=True, map_location="cpu")
    info = parent["info"]
    if (info["seed"] != seed or info["budget"] != "pilot" or
            (parent.get("stage", "initial"), parent.get("step", 0)) !=
            (("initial", 0) if args.start == "zero" else ("dialogue", 1024))):
        raise ValueError("Mismatched start")
    del parent
    net.to(device)
    opt = adam(net, rate=.00015)
    practice, val = bank()
    rows = [r for k in SKILLS for r in practice[k]]
    dev = [r for k in SKILLS for r in val[k]]
    x, y = pack(rows, vocab, device)
    probes = {k: pack(dev, vocab, device, k) for k in ("clean", "blind", "shuffled")}
    if args.pilot:
        probes["shuffled"] = pack(dev, vocab, device, "pilot_shift")
    probes["practice"] = pack([r for k in SKILLS for r in practice[k][:48]], vocab, device)
    total = 384 if args.pilot else READINGS[-1]
    ids = order(practice, seed, total)
    take = torch.tensor(ids, device=device)
    sets = ("stories", "dialogue")
    books = [text_windows(data, p, seed+9000, total) for p in sets]
    valid = {p: text_windows(data, p, 7420, 8, True).to(device) for p in sets}
    config = dict(info, parameters=N, start=args.start, prior=0 if args.start == "zero" else 5120,
                  mode=args.mode, device=device, shift=1 if args.pilot else 8, source=args.sha256, total=total,
                  practice=digest(rows), dev=digest(dev), order=digest(ids),
                  corpora=[file_sha256(data/p) for p in sets],
                  windows=[digest(t.tolist()) for t in books], steps=READINGS,
                  controls={k: max(sum(a == b for _, a in v) for b in set(a for _, a in v))
                            for k, v in val.items()})
    root.mkdir(mode=0o700)
    tick, elapsed, labels, positions = time.monotonic(), 0., 0, 0
    print(json.dumps({"design": config}), flush=True)
    for i in range(total+1):
        if i in READINGS:
            if device == "cuda":
                torch.cuda.synchronize()
            elapsed += time.monotonic()-tick
            results = measure(net, probes, valid, device, i in (0, 32, 128, 384) or i >= 768)
            row = dict(step=i, seconds=elapsed, supervised=labels, positions=positions, **results)
            if i in (384, 1536, 3072, 6144, 12288):
                row["checkpoint"] = save(root/f"step-{i}.pt", dict(info=info, config=config,
                                          net=net.state_dict(), opt=opt.state_dict(), cursor=i,
                                          cpu=torch.get_rng_state(), stage="numbers",
                                          gpu=torch.cuda.get_rng_state() if device == "cuda" else None))
            print(json.dumps(row, allow_nan=False), flush=True)
            if i == total:
                break
            tick = time.monotonic()
        terms = []
        with amp(device):
            if args.mode != "language":
                a, b = x[take[i]], y[take[i]]
                terms.append(F.cross_entropy(net(a).flatten(0, 1), b.flatten()))
                positions += a.numel()
                labels += 12
            if args.mode != "numbers":
                pair = torch.stack([t[i] for t in books]).to(device)
                terms.append(lm(net, pair))
                positions += pair.size(0)*(pair.size(1)-1)
            loss = sum(terms)/len(terms)
        update(net, opt, loss)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for name in ("data", "source", "out"):
        p.add_argument(name, type=Path)
    p.add_argument("sha256")
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--start", choices=("zero", "continue"), required=True)
    p.add_argument("--mode", choices=("mixed", "language", "numbers"), default="mixed")
    p.add_argument("--device", choices=("cuda", "cpu"), required=True)
    p.add_argument("--pilot", action="store_true")
    run(p.parse_args())
