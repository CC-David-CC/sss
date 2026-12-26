"""Matched causal and sentence-packet language training with private checkpoints."""

import argparse
from contextlib import nullcontext
import json
import os
from pathlib import Path
import random
import time

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from sss.records import digest, file_sha256
from sss.suites.ascii_school.move_dialogue import WORDS, VOCAB
from .structured_teaching import Block
from .story_dialogue_corpus import EOD, V

SCHEDULE = {"pilot": (4096, 1024), "long": (65536, 16384)}
SEED = 7310
N = 30482944


def boundary_ids(folder):
    lex = [bytes.fromhex(x) for x in json.loads((folder/"lex.json").read_bytes())]
    if len(lex) != V-256 or lex[:len(WORDS)+1] != [s.encode() for s in WORDS+[EOD]]:
        raise ValueError("Invalid vocabulary")
    return [lex.index(k) for k in (b".", b"?", b"!", b"<end>", EOD.encode())]


def mask_for(x, packet, ends):
    """The last token summarizes a completed packet. Never read a future token."""
    n = x.size(1)
    causal = torch.ones(n, n, dtype=torch.bool, device=x.device).tril()
    stop = ends[x]
    docs = (x == len(WORDS)).long()
    doc = docs.cumsum(1)-docs
    within = causal & (doc[:, :, None] == doc[:, None, :])
    if packet:
        p = stop.cumsum(1)-stop.long()
        within &= (p[:, :, None] == p[:, None, :]) | stop[:, None, :]
    return within[:, None, :, :]


class Layer(Block):
    def forward(self, x, mask):
        b, n, d = x.shape
        q, k, v = self.qkv(self.before(x)).view(b, n, 3, self.heads, d//self.heads).permute(2, 0, 3, 1, 4)
        y = F.scaled_dot_product_attention(q, k, v, attn_mask=mask)
        x = x+self.out(y.transpose(1, 2).reshape(b, n, d))
        a, b = self.up(self.post(x)).chunk(2, -1)
        return x+self.down(F.silu(a)*b)


class TextModel(nn.Module):
    def __init__(self, packet, boundaries, d=512, f=1616, heads=8, blocks=8):
        super().__init__()
        self.packet = packet
        self.word = nn.Embedding(V, d)
        self.position = nn.Embedding(256, d)
        self.blocks = nn.ModuleList(Layer(d, f, heads) for _ in range(blocks))
        self.norm = nn.RMSNorm(d, eps=1e-5)
        ends = torch.zeros(V, dtype=torch.bool)
        ends[boundaries] = True
        self.register_buffer("ends", ends)
        for name, p in self.named_parameters():
            if p.ndim == 2:
                nn.init.normal_(p, std=.005 if name.endswith(("out.weight", "down.weight")) else .02)

    def forward(self, x, last=False):
        mask = mask_for(x, self.packet, self.ends)
        z = self.word(x)+self.position.weight[:x.size(1)]
        for block in self.blocks:
            z = block(z, mask)
        if last:
            z = z[:, -1]
        return F.linear(self.norm(z), self.word.weight)


def amp(device):
    return torch.autocast("cuda", dtype=torch.bfloat16) if device == "cuda" else nullcontext()


def adam(net, rate=.0003):
    return torch.optim.AdamW(net.parameters(), lr=rate, betas=(.9, .95), weight_decay=.01,
                             fused=net.word.weight.is_cuda)


def update(net, opt, loss):
    opt.zero_grad(set_to_none=True)
    loss.backward()
    torch.nn.utils.clip_grad_norm_(net.parameters(), 1., error_if_nonfinite=True)
    opt.step()


def windows(path, count, seed):
    data = np.memmap(path, mode="r", dtype="<u2")
    blocks = (len(data)-1)//256
    starts = random.Random(seed).sample(range(blocks), count*8)
    return data, np.array(starts).reshape(count, 8)


def fetch(source, i, device):
    data, ids = source
    positions = ids[i, :, None]*256 + np.arange(257)
    return torch.from_numpy(data[positions].astype(np.int64)).to(device)


def language_loss(net, batch):
    x = batch[:, :-1]
    y = batch[:, 1:].masked_fill(x == len(WORDS), -100)
    return F.cross_entropy(net(x).flatten(0, 1), y.flatten())


@torch.no_grad()
def evaluate(net, sets, device):
    net.eval()
    with amp(device):
        out = {k: torch.stack([language_loss(net, row) for row in rows]).mean().item()
               for k, rows in sets.items()}
    net.train()
    return out


def save(path, data):
    tmp = path.with_suffix(".part")
    with tmp.open("xb") as f:
        torch.save(data, f)
        f.flush()
        os.fsync(f.fileno())
    tmp.rename(path)
    return file_sha256(path)


def run(data, out, model, budget, seed, device):
    out.mkdir(mode=0o700)
    torch.manual_seed(seed)
    limits = SCHEDULE[budget]
    ends = boundary_ids(data)
    net = TextModel(model == "packet", ends).to(device)
    if sum(p.numel() for p in net.parameters()) != N:
        raise ValueError("Mismatched size")
    opt = adam(net)
    valid = {}
    for part in ("stories", "dialogue"):
        seq = windows(data/(part+"-val"), 16, 7420)
        valid[part] = [fetch(seq, i, device) for i in range(16)]
    info = dict(model=model, parameters=N, seed=seed, budget=budget, limits=limits,
                lexicon=file_sha256(data/"lex.json"), version=str(torch.__version__))
    start = time.monotonic()
    initial = save(out/"initial.pt", dict(info=info, net=net.state_dict()))
    print(json.dumps(dict(info=info, initial=initial, validation=evaluate(net, valid, device))), flush=True)
    for stage, total in zip(("stories", "dialogue"), limits, strict=True):
        batches = windows(data/stage, total, seed)
        print(json.dumps(dict(stage=stage, order=digest(batches[1].tolist()),
                              corpus=file_sha256(data/stage))), flush=True)
        interval = []
        for i in range(total):
            count = i+1
            for group in opt.param_groups:
                group["lr"] = .0003*min(1., count/128) if stage == "stories" else .00015
            with amp(device):
                loss = language_loss(net, fetch(batches, i, device))
            update(net, opt, loss)
            interval.append(loss.detach())
            if count in (1, 32, 128, 256, 512, 1024, 2048, total) or count % 4096 == 0:
                reading = dict(stage=stage, step=count, positions=count*2048,
                               practice=torch.stack(interval).mean().item(),
                               validation=evaluate(net, valid, device))
                interval.clear()
                if count == total or count % 8192 == 0:
                    reading["checkpoint"] = save(out/f"{stage}-{count}.pt", dict(
                        info=info, stage=stage, step=count, net=net.state_dict(),
                        opt=opt.state_dict(), rng=torch.get_rng_state()))
                reading.update(seconds=time.monotonic()-start, peak=torch.cuda.max_memory_allocated()
                               if device == "cuda" else None)
                print(json.dumps(reading, allow_nan=False), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("data", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("model", choices=("sequence", "packet"))
    p.add_argument("--budget", choices=SCHEDULE, default="pilot")
    p.add_argument("--seed", type=int, default=SEED)
    p.add_argument("--device", choices=("cpu", "cuda"), required=True)
    args = p.parse_args()
    if args.device == "cuda":
        if torch.cuda.device_count() != 1 or not torch.cuda.is_bf16_supported():
            raise ValueError("Expected one BF16 GPU")
        torch.cuda.set_per_process_memory_fraction(.73)
    run(args.data, args.out, args.model, args.budget, args.seed, args.device)
