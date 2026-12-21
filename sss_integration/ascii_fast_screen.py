"""A single scratch 30M training batch shared across low-cost diagnostic contrasts."""

import argparse
import time
from pathlib import Path

import torch
import torch.nn.functional as F

from sss.records import canonical, digest

from .ascii_packed import (
    binary,
    expand_binary,
    expand_ternary,
    gradient_pack,
    gradient_read,
    ternary,
)
from .ascii_recurrent import budget, inputs, new_model, practice
from .ascii_school_cuda import identity, make_opt


def compress(t, bits):
    if bits == 32:
        return t, t.nbytes
    if bits not in (1, 2, 4, 8):
        raise ValueError("Unsupported gradient representation")
    if bits == 1:
        packet = binary(t)
        value = expand_binary(packet)
    elif bits == 2:
        packet = ternary(t)
        value = expand_ternary(packet)
    else:
        packet = gradient_pack(t, bits)
        value = gradient_read(packet)
    return value, packet["data"].nbytes + packet["scale"].nbytes


def gram(a, b):
    aa = (a * a).sum(dtype=torch.float64).item()
    bb = (b * b).sum(dtype=torch.float64).item()
    ab = (a * b).sum(dtype=torch.float64).item()
    return {
        "aa": aa,
        "bb": bb,
        "ab": ab,
        "cosine": ab / (aa * bb) ** 0.5 if aa * bb else None,
    }


def flat(params):
    return torch.cat([p.detach().reshape(-1) for p in params])


def run(out, seed):
    budget()
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    out.mkdir(mode=0o700)
    start = time.monotonic()
    m = new_model(seed)
    parent = identity(m)
    params = list(m.parameters())
    base = flat(params)
    batch = practice()[:2]
    x, y = inputs(batch)

    def objectives():
        z = m(x)
        ce = F.cross_entropy(z.transpose(1, 2), y, reduction="none")
        return ce.sum(1) / (y != -100).sum(1)

    counts = (y != -100).sum(1)

    def total(losses):
        return (losses * counts).sum() / counts.sum()

    losses = objectives()
    a, b = [flat(torch.autograd.grad(v, params, retain_graph=True)) for v in losses]
    total(losses).backward()
    g = flat(p.grad for p in params)
    reconstructed = (a * counts[0] + b * counts[1]) / counts.sum()
    discrepancy = float((g - reconstructed).norm() / g.norm())
    if discrepancy > 1e-5:
        raise ValueError("Per-example derivative mismatch")
    del reconstructed
    gradients = []
    for bits in (32, 8, 4, 2, 1):
        budget()
        qa, na = compress(a, bits)
        qb, nb = compress(b, bits)
        gradients.append(dict(bits=bits, pair_bytes=na + nb, **gram(qa, qb)))
        del qa, qb
    opt = make_opt(m, 0.00055)
    torch.nn.utils.clip_grad_norm_(params, 1.0, foreach=True, error_if_nonfinite=True)
    opt.step()
    adam = flat(params) - base
    del opt
    sgd = -g * (adam.norm(dtype=torch.float64) / g.norm(dtype=torch.float64))
    axes = gram(adam, sgd)
    if abs(axes["bb"] / axes["aa"] - 1) > 1e-6:
        raise ValueError("Unmatched displacement lengths")
    if abs(axes["cosine"]) >= 0.99999:
        raise ValueError("Loss plane has insufficient rank")

    @torch.no_grad()
    def proposal(u, v):
        update = adam * u + sgd * v
        offset = 0
        for p in params:
            n = p.numel()
            p.copy_(
                (base[offset : offset + n] + update[offset : offset + n]).view_as(p)
            )
            offset += n
        actual = objectives()
        return {
            "adam": u,
            "sgd": v,
            "loss": float(total(actual)),
            "per_example": actual.tolist(),
            "predicted_delta": [float(torch.dot(t, update)) for t in (a, b)],
        }

    grid = []
    for u in (-0.25, 0.0, 0.25, 0.5, 1.0):
        budget()
        for v in (-0.25, 0.0, 0.25, 0.5, 1.0):
            grid.append(proposal(u, v))
    chosen = min(grid, key=lambda r: r["loss"])
    safe = [
        r
        for r in grid
        if all(
            x <= y
            for x, y in zip(r["per_example"], losses.detach().tolist(), strict=True)
        )
    ]
    selected = min(safe, key=lambda r: r["loss"])
    origin = proposal(0.0, 0.0)
    if identity(m) != parent or origin["loss"] != float(total(losses).detach()):
        raise ValueError("Origin mismatch")
    report = {
        "version": "sss-fast-2",
        "seed": seed,
        "parent": parent,
        "batch": digest([[e["lesson_id"], e["mask"].hex()] for e in batch]),
        "labels": counts.tolist(),
        "steps": 1,
        "parameters": base.numel(),
        "torch": str(torch.__version__),
        "compression": gradients,
        "reconstruction_relative_error": discrepancy,
        "axes": axes,
        "grid": grid,
        "best_training": chosen,
        "best_nondegrading": selected,
        "wall_seconds": time.monotonic() - start,
    }
    tmp = out / "pending.json"
    tmp.write_bytes(canonical(report))
    tmp.rename(out / "screen.json")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("destination", type=Path)
    p.add_argument("--seed", type=int, default=4201)
    args = p.parse_args()
    run(args.destination, args.seed)
