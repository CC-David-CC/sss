"""Measure selection and use separately on the same 30M packet language model."""

import argparse
import json
from pathlib import Path
import random
import time

import torch
from torch import nn
from torch.nn import functional as F

from sss.records import digest
from sss.suites.ascii_school.evidence_numbers import panels, VIEWS
from sss.suites.ascii_school.move_dialogue import VOCAB
from sss.suites.ascii_school.number_stories import READINGS
from .arithmetic_probe import load_model
from .number_stories import text_windows, lm, checks
from .story_dialogue import mask_for, amp, save, update
from .story_dialogue_corpus import encode


def pack(examples, vocab, device):
    def token(w):
        ids = encode(w.encode(), vocab)[:-1]
        if len(ids) != 1 or ids[0] in {VOCAB["?"], VOCAB["."], VOCAB["<end>"]}:
            raise ValueError("Expected one ordinary token")
        return ids[0]

    def row(e):
        board = [VOCAB["<user>"], token(e["owner"]), VOCAB["?"]]
        for key, values in e["rows"]:
            board.extend([token(key), *map(token, values), VOCAB["."]])
        question = [token("how"), token("many"), token("red" if e["kind"] == "count" else "now"),
                    VOCAB["?"], VOCAB["<bot>"]]
        answer = [token(d) for d in str(e["answer"])] + [VOCAB["<end>"]]
        return board, question, answer+[-100]*(3-len(answer)), e["support"]

    return tuple(torch.tensor(col, device=device) for col in zip(*map(row, examples), strict=True))


def hidden(net, x, z):
    mask = mask_for(x, net.packet, net.ends)
    z = z + net.position.weight[:x.size(1)]
    for layer in net.blocks:
        z = layer(z, mask)
    return net.norm(z)


class Reader(nn.Module):
    def __init__(self, net):
        super().__init__()
        self.net = net
        self.location = nn.Linear(net.word.embedding_dim, 1, bias=False)

    def scores(self, board):
        z = hidden(self.net, board, self.net.word(board))
        return self.location(z[:, 10::8]).squeeze(-1).float()

    def read(self, board, question, previous, scores, force=None):
        # Only the chosen six fields can enter the answer pass. No row ID or owner.
        net = self.net
        facts = board[:, 3:].reshape(-1, 4, 8)[:, :, 1:7]
        choice = scores.argmax(1) if force is None else force
        chosen = facts[torch.arange(len(facts), device=board.device), choice]
        tokens = torch.cat((board[:, :1], chosen, question, previous), dim=1)
        z = net.word(tokens)
        if self.training and force is None:
            # Forward values equal the discrete gather. This extra term sends a
            # biased soft-routing gradient only to the row scores.
            soft = scores.softmax(1)
            extra = ((soft-soft.detach())[:, :, None, None] * net.word(facts).detach()).sum(1)
            z = torch.cat((z[:, :1], z[:, 1:7]+extra, z[:, 7:]), dim=1)
        return F.linear(hidden(net, tokens, z)[:, 11:], net.word.weight)


def corrupt(board, kind, shift):
    if kind == "blind":
        return board[:, :1].expand_as(board).clone()
    if kind == "shuffled":
        return torch.cat((board[:, :3], board[:, 3:].roll(shift, 0)), 1)
    return board


def losses(reader, data, condition, step):
    board, question, answer, target = data
    board = corrupt(board, condition, 1)
    scores = reader.scores(board)
    out = reader.read(board, question, answer[:, :-1].clamp_min(0), scores)
    teach = condition != "free" and not (condition == "withdraw" and step > 384)
    return (F.cross_entropy(out.flatten(0, 1), answer.flatten())
            + (.25 if teach else 0.)*F.cross_entropy(scores, target))


def summary(ids):
    flags = ids.reshape(-1, len(VIEWS))
    both = flags & flags[:, :1]
    return dict(original=int(flags[:, 0].sum()), groups=int(flags.all(1).sum()),
                pairs=both[:, 1:].sum(0).tolist())


@torch.no_grad()
def measure(reader, data, device):
    reader.eval()
    results = {}
    with amp(device):
        for kind, part in zip(("story", "count"), zip(*(x.chunk(2) for x in data), strict=True), strict=True):
            board, q, ans, target = part
            scores = reader.scores(board)
            found = scores.argmax(1) == target
            metrics = {"location": summary(found)}
            for mode in ("learned", "oracle", "wrong", "blind", "shuffled"):
                x = corrupt(board, mode, len(VIEWS))
                route = reader.scores(x) if mode in ("blind", "shuffled") else scores
                force = {"oracle": target, "wrong": (target+1) % 4}.get(mode)
                logits = reader.read(x, q, ans[:, :-1].clamp_min(0), route, force)
                hit = checks(logits, ans)
                metrics[mode] = summary(hit)
                if mode == "learned":
                    metrics["joint"] = summary(hit & found)
                    metrics["distinct_first"] = len(logits[:, 0].argmax(1).unique())
            results[kind] = metrics
    reader.train()
    return results


def color_pack(rows, vocab, device):
    from sss.suites.ascii_school.requested_color import COLORS
    x, q, a, pos = pack(rows, vocab, device)
    q[:, 2] = torch.tensor([vocab[r["color"].encode()] for r in rows], device=device)
    if len(set(vocab[k.encode()] for k in COLORS)) != 3:
        raise ValueError("Color vocabulary")
    return x, q, a, pos


@torch.no_grad()
def color_report(reader, data, device):
    reader.eval()
    x, q, a, target = data
    with amp(device):
        scores = reader.scores(x)
        choice = scores.argmax(1)
        out = dict(found=int((choice == target).reshape(-1, 3).all(1).sum()))
        if not (choice[0::3] == choice[1::3]).all() or not (choice[0::3] == choice[2::3]).all():
            raise ValueError("Color bypassed the selection boundary")
        for name, forced in (("learned", None), ("oracle", target), ("fixed", None),
                             ("wrong", (target+1) % 4)):
            prompt = q[::3].repeat_interleave(3, 0) if name == "fixed" else q
            logits = reader.read(x, prompt, a[:, :-1].clamp_min(0), scores, forced)
            passed = checks(logits, a).reshape(-1, 3)
            out[name] = dict(groups=int(passed.all(1).sum()), by_color=passed.sum(0).tolist())
        if out["fixed"]["groups"]:
            raise ValueError("Constant color passed unequal answers")
    reader.train()
    return out


def prepare_colors(practice, order, seed, vocab, device):
    from sss.suites.ascii_school.requested_color import COLORS, ask, questions, schedule
    rows = questions()
    val = color_pack(rows, vocab, device)
    requests = list(schedule(order, seed))
    entries = [ask(r, c) for r in practice if r["kind"] == "count" for c in COLORS]
    _, q, a, _ = color_pack(entries, vocab, device)
    return (val, torch.tensor(requests, device=device), q.view(-1, 3, 5),
            a.view(-1, 3, 3), dict(panel=digest(rows), schedule=digest(requests)))


def run(args):
    device, seed = args.device, args.seed
    if device == "cuda":
        if torch.cuda.device_count() != 1 or not torch.cuda.is_bf16_supported():
            raise ValueError("Expected one BF16 GPU")
        torch.cuda.set_per_process_memory_fraction(.72)
    net, vocab = load_model(args.data, args.source, args.sha256)
    parent = torch.load(args.source, map_location="cpu", weights_only=True)
    origin = parent.get("stage", "initial"), parent.get("step", 0)
    expected = ("initial", 0) if args.start == "zero" else ("dialogue", 1024)
    if (origin != expected or not net.packet or parent["info"]["seed"] != seed
            or parent["info"]["budget"] != "pilot"):
        raise ValueError("Wrong starting point")
    info = parent["info"]
    del parent
    torch.manual_seed(seed)
    reader = Reader(net).to(device)
    opt = torch.optim.AdamW(reader.parameters(), lr=.00015, betas=(.9, .95),
                            weight_decay=.01, fused=device == "cuda")
    practice, dev = panels()
    bank, val = (pack(rows, vocab, device) for rows in (practice, dev))
    steps = 384 if args.pilot else READINGS[-1]
    rng = random.Random(seed)
    # Four stories and four count questions per step, with independent cyclic donors.
    order = [[rng.sample(range(k, k+384), 4) for k in (0, 384)] for _ in range(steps)]
    ids = torch.tensor(order, device=device)
    text = [text_windows(args.data, part, seed+9000, steps) for part in ("stories", "dialogue")]
    config = dict(info, total=sum(p.numel() for p in reader.parameters()), source=args.sha256,
                  condition=args.condition, start=args.start, steps=steps, device=device,
                  practice=digest(practice), validation=digest(dev), order=digest(order),
                  text=[digest(t.tolist()) for t in text])
    if args.colors:
        if args.condition != "taught":
            raise ValueError("Color comparison requires matched row teaching")
        panel, requests, prompts, targets, receipt = prepare_colors(practice, order, seed, vocab, device)
        config.update(colors=args.colors, colors_receipt=receipt)
    print(json.dumps(dict(design=config)), flush=True)
    args.out.mkdir(mode=0o700)
    tick, seconds = time.monotonic(), 0.
    for i in range(steps+1):
        if i in READINGS:
            if device == "cuda":
                torch.cuda.synchronize()
            seconds += time.monotonic()-tick
            report = dict(step=i, seconds=seconds, **measure(reader, val, device))
            if args.colors:
                report["colors"] = color_report(reader, panel, device)
            if i in (384, 1536, 6144, 12288):
                report["checkpoint"] = save(args.out/f"step-{i}.pt", dict(config=config, step=i,
                                           reader=reader.state_dict(), opt=opt.state_dict()))
            print(json.dumps(report, allow_nan=False), flush=True)
            if i == steps:
                break
            tick = time.monotonic()
        examples = [t[ids[i].flatten()] for t in bank]
        if args.colors == "varied":
            positions = ids[i, 1]-384
            examples[1][4:] = prompts[positions, requests[i]]
            examples[2][4:] = targets[positions, requests[i]]
        if args.condition == "shuffled":
            # Rotate the facts within each task, leaving the original target fixed.
            x = examples[0].clone()
            x[:, 3:] = x[:, 3:].reshape(2, 4, -1).roll(1, 1).reshape(8, -1)
            examples[0] = x
        with amp(device):
            mode = "taught" if args.condition == "shuffled" else args.condition
            task = losses(reader, examples, mode, i+1)
            language = lm(net, torch.stack([t[i] for t in text]).to(device))
        update(reader, opt, (task+language)*.5)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for name in ("data", "source", "out"):
        p.add_argument(name, type=Path)
    p.add_argument("sha256")
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--start", choices=("zero", "continue"), required=True)
    p.add_argument("--condition", choices=("taught", "withdraw", "free", "blind", "shuffled"),
                   default="taught")
    p.add_argument("--device", choices=("cuda", "cpu"), required=True)
    p.add_argument("--colors", choices=("red", "varied"))
    p.add_argument("--pilot", action="store_true")
    run(p.parse_args())
