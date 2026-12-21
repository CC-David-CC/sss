"""No-training tests of cached attention and recurrent state on SSS dense parents."""

import csv
import json
import sys
import time
from pathlib import Path

import torch
import torch.nn.functional as F

from sss.suites.ascii_school.residual_report import require
from sss_integration.ascii_recurrent import repeated

from .needle_move import (
    file_sha256,
    identity,
    load_checkpoint,
    materialize,
    new_model,
    variants,
)


def chunk(net, x, start, cache, window):
    b, t = x.shape[:2]
    pos = torch.arange(start, start + t)
    theta = pos[:, None] * net.omega
    c, s = theta.cos(), theta.sin()
    out = []
    require(len(cache) == len(net.layers), "Bad cache depth")
    for layer, previous in zip(net.layers, cache, strict=True):
        d = layer.d

        def split(z, width=layer.h):
            return z.view(b, t, -1, width).transpose(1, 2)

        def rotate(z, split=split):
            l, r = split(z).chunk(2, dim=-1)
            return torch.cat((l * c - r * s, l * s + r * c), dim=-1)

        q, k, v = layer.qkv(layer.p(x)).split(
            (d, layer.g * layer.h, layer.g * layer.h), -1
        )
        q, k, v = rotate(q), rotate(k), split(v)
        if start:
            require(
                previous is not None
                and previous[0].shape[2] == min(start, window or start),
                "Stale cache",
            )
            k, v = [
                torch.cat((a, z), dim=2) for a, z in zip(previous, (k, v), strict=True)
            ]
        else:
            require(previous is None, "Missing reset")
        gap = pos[:, None] - torch.arange(start + t - k.shape[2], start + t)
        mask = gap >= 0
        if window:
            mask &= gap < window
        a = F.scaled_dot_product_attention(q, k, v, attn_mask=mask, enable_gqa=True)
        x = x + layer.o(a.transpose(1, 2).reshape(b, t, d))
        u, w = layer.up(layer.post(x)).chunk(2, -1)
        x = x + layer.down(F.silu(u) * w)
        out.append(tuple(z[:, :, -window:].clone() for z in (k, v)))
    return x, out


def execute(net, x, mode, split):
    require(
        mode in ("full", "local", "hidden", "reinject", "separate")
        and 0 < split <= x.size(1),
        "Bad mode",
    )
    repeat = mode not in ("full", "local")
    window = 64 if mode == "local" else 0
    caches = [[None] * len(net.layers) for _ in range(1 + int(repeat))]
    output = []
    for start in range(0, x.size(1), split):
        initial = x[:, start : start + split]
        h, caches[0] = chunk(net, initial, start, caches[0], window)
        if repeat:
            if mode == "reinject":
                h = h + initial
            h, caches[1] = chunk(net, h, start, caches[1], window)
            if mode == "separate":
                h = h + initial
        output.append(F.linear(net.final(h), net.embed.weight))
    storage = sum(
        z.untyped_storage().nbytes() for cache in caches for pair in cache for z in pair
    )
    return torch.cat(output, 1), storage


def probe(net, batch, mode):
    x, y = materialize(batch, "cpu")
    j = batch[0][1].index(1) - 1
    require(all(m.index(1) == j + 1 for _, m in batch), "Unaligned")
    spans = []
    for ids, m in batch:
        key = ids.split(b"Key ")[-1][:9]
        a = ids.index(key + b"=") + 10
        require(ids[a : a + 16] == ids[j + 1 : j + 17], "Wrong source")
        spans.append(a)
    require(len(set(spans)) == 1, "Mixed distances")
    a = spans[0]
    tic = time.monotonic()
    inputs = net.embed(x).detach().requires_grad_()
    logits, _ = execute(net, inputs, mode, x.size(1))
    first = F.cross_entropy(logits[:, j], y[:, j], reduction="sum")
    grad = torch.autograd.grad(first, inputs)[0]
    require(grad[:, j + 1 :].count_nonzero() == 0, "Future token dependence")
    with torch.no_grad():
        prefix, storage = execute(net, inputs[:, : j + 1], mode, j)
        torch.testing.assert_close(prefix[:, -1], logits[:, j], atol=3e-4, rtol=3e-4)
        if mode in ("full", "reinject"):
            reference = repeated(net, x, 1 if mode == "full" else 2, 1)
            torch.testing.assert_close(logits, reference, rtol=3e-4, atol=3e-4)
        correct = logits.argmax(-1) == y
        return {
            "distance": j - a,
            "n": len(batch),
            "exact": int((correct | (y == -100)).all(1).sum()),
            "first": int(correct[:, j].sum()),
            "source_grad": float(grad[:, a : a + 16].flatten(1).norm(dim=1).mean()),
            "cache_bytes": storage // len(batch),
            "seconds": time.monotonic() - tic,
        }


def run(root):
    torch.set_num_threads(2)
    items = list(variants(2))
    pins = json.loads(Path("docs/residual/dense512/sources.json").read_text())
    require([p["seed"] for p in pins] == [4201, 4202, 4203], "Bad pins")
    for p in pins:
        seed = p["seed"]
        path = root / f"dense-{seed}-512-v1" / "slot0.pt"
        require(file_sha256(path) == p["checkpoint"], "Checkpoint mismatch")
        net = new_model(seed).eval().requires_grad_(False)
        net.eval_dtype = torch.float32
        net.load_state_dict(load_checkpoint(path)["weights"])
        require(identity(net) == p["candidate"], "Bad candidate")
        for name in ("early", "middle", "late"):
            batch = [pair for k, pair in items if k == name]
            require(len(batch) == 4, "Incomplete group")
            for mode in ("full", "local", "hidden", "reinject", "separate"):
                yield dict(
                    seed=seed, position=name, mode=mode, **probe(net, batch, mode)
                )
        require(identity(net) == p["candidate"], "Mutation")


if __name__ == "__main__":
    data = list(run(Path(sys.argv[1])))
    w = csv.DictWriter(sys.stdout, list(data[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(data)
