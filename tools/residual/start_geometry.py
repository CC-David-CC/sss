"""Short first-layer initialization screen. Only practice items are read."""

import csv
import sys
import time
from pathlib import Path

import torch
import torch.nn.functional as F

from .skill_projection import materialize, new_model, practice, require


def directions(x, w, mode):
    require(x.ndim == 2 and w.ndim == 2 and x.size(1) == w.size(1), "Shape mismatch")
    if mode == "random":
        return w
    z = x - x.mean(0)
    if mode == "orthogonal":
        u = torch.linalg.qr(w.T).Q.T
    elif mode == "sample":
        u = z[torch.randperm(len(z))[: len(w)]]
    else:
        require(mode in ("pca", "white"), "Unknown mode")
        e, v = torch.linalg.eigh(z.T @ z / len(z))
        if mode == "pca":
            u = v[:, -len(w) :].T.flip(0)
            u = u * torch.sign((w * u).sum(1, keepdim=True))
        else:
            u = ((w @ v) / (e.clamp_min(0) + e.max() * 0.01).sqrt()) @ v.T
    result = F.normalize(u) * w.norm(dim=1, keepdim=True)
    require(torch.allclose(result.norm(dim=1), w.norm(dim=1), atol=1e-6), "Norm drift")
    return result


@torch.no_grad()
def start(net, batch, mode):
    if mode == "random":
        return
    x, _ = batch
    layer = net.layers[0]
    h = []
    hook = layer.up.register_forward_pre_hook(lambda m, args: h.append(args[0]))
    try:
        net(x)
    finally:
        hook.remove()
    z = h[0][x != 0]
    w = layer.up.weight[:32]
    w.copy_(directions(z, w, mode))


def loss(net, batch):
    x, y = batch
    return F.cross_entropy(net(x).flatten(0, 1), y.flatten())


def run(bank):
    torch.set_num_threads(2)
    pools = practice(bank)
    batches = [[p[i] for p in pools.values()] for i in range(9)]
    require(len({x for b in batches for x, _ in b}) == 189, "Duplicate sequence")
    batches = [materialize(b, "cpu") for b in batches]
    for seed in (4201, 4202, 4203):
        modes = ["random", "orthogonal", "sample", "pca", "white"]
        k = seed - 4201
        for mode in modes[k:] + modes[:k]:
            net = new_model(seed)
            opt = torch.optim.AdamW(net.parameters(), lr=0.00055, foreach=False)
            t = time.perf_counter()
            start(net, batches[0], mode)
            init = time.perf_counter() - t
            torch.manual_seed(seed + 10000)
            elapsed = 0
            for i, b in enumerate(batches[:-1], 1):
                t = time.perf_counter()
                opt.zero_grad(set_to_none=True)
                l = loss(net, b)
                l.backward()
                g = torch.nn.utils.clip_grad_norm_(
                    net.parameters(), 1, error_if_nonfinite=True
                )
                opt.step()
                elapsed += time.perf_counter() - t
                with torch.no_grad():
                    held = float(loss(net, batches[-1]))
                yield {
                    "seed": seed,
                    "mode": mode,
                    "step": i,
                    "init_s": init,
                    "train_s": elapsed,
                    "train_nll": float(l.detach()),
                    "grad_norm": float(g),
                    "held_nll": held,
                }
            del opt, net


if __name__ == "__main__":
    for j, row in enumerate(run(Path(sys.argv[1]))):
        if j == 0:
            writer = csv.DictWriter(sys.stdout, list(row), lineterminator="\n")
            writer.writeheader()
        writer.writerow(row)
        sys.stdout.flush()
