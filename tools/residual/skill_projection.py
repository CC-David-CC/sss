"""Practice-only local loss geometry on the final RMS scale of a sealed 30M model."""

import csv
import gzip
import json
import sys
import time
from pathlib import Path

import torch
import torch.nn.functional as F

from sss.suites.ascii_school import SKILLS
from sss.suites.ascii_school.residual_report import require
from sss.suites.ascii_school.school import verify
from sss_integration.ascii_head_screen import PIN

from .needle_move import file_sha256, identity, load_checkpoint, materialize, new_model


def joint(g, d):
    # Hildreth coordinate updates on the dual, enforcing every halfspace.
    norms = g.norm(dim=1)
    u = g[norms > 0] / norms[norms > 0, None]
    if not len(u):
        return d.clone()
    lam = torch.zeros(len(u), dtype=g.dtype)
    x = d.clone()
    for _ in range(4096):
        old = x.clone()
        for i, row in enumerate(u):
            inc = max(-float(lam[i]), float(row @ x))
            x -= inc * row
            lam[i] += inc
        if (
            (old - x).norm() < 1e-11
            and (u @ x).max() < 1e-10
            and (lam * (u @ x)).abs().max() < 1e-10
        ):
            return x
    raise ValueError("Projection failed to converge")


def pairwise(g):
    x = -g.clone()
    for row in g:
        if row.norm() > 0:
            x -= (x @ row).clamp_min(0)[:, None] * row / (row @ row)
    return x.mean(0)


def basis(grads, k):
    _, s, v = torch.linalg.svd(grads, full_matrices=False)
    require(len(s) >= k and s[k - 1] > s[0] * 1e-12, "Rank deficient")
    q = v[:k]
    require((q @ q.T - torch.eye(k)).abs().max() < 1e-9, "Bad basis")
    return q


def practice(bank):
    require(file_sha256(bank / "manifest.json") == PIN, "Changed bank")
    path = bank / "practice.jsonl.gz"
    require(
        file_sha256(path)
        == json.loads((bank / "manifest.json").read_text())["sha256"]["practice"],
        "Changed practice",
    )
    pools = {s: [] for s in sorted(SKILLS)}
    seen = set()
    with gzip.open(path, "rb") as f:
        for line in f:
            r = json.loads(line)
            p = pools[r["skill"]]
            if len(p) < 16:
                require(r["id"] not in seen, "Repeated item")
                seen.add(r["id"])
                p.append(verify(r))
    require(len(seen) == 336, "Incomplete practice")
    return pools


def cached(net, pools):
    rows = []
    capture = []
    hook = net.final.register_forward_pre_hook(lambda m, args: capture.append(args[0]))
    w = net.final.weight.double()
    e = net.embed.weight.double()
    try:
        for i in (0, 8):
            for pool in pools.values():
                x, y = materialize(pool[i : i + 8], "cpu")
                logits = net(x)
                h = capture.pop().double()
                a = h * (h.square().mean(-1, keepdim=True) + net.final.eps).rsqrt()
                keep = y != -100
                require(
                    torch.allclose(
                        F.linear(a[keep] * w, e),
                        logits[keep].double(),
                        atol=1e-4,
                        rtol=1e-5,
                    ),
                    "Cache mismatch",
                )
                for j in range(8):
                    rows.append((a[j, keep[j]], y[j, keep[j]]))
    finally:
        hook.remove()
    features = torch.cat([p for p, _ in rows])
    labels = torch.cat([p for _, p in rows])
    sizes = torch.tensor([len(t) for _, t in rows])
    index = torch.repeat_interleave(torch.arange(len(rows)), sizes)

    def losses(weight):
        values = F.cross_entropy(
            F.linear(features * weight, e), labels, reduction="none"
        )
        return values.new_zeros(len(rows)).index_add(0, index, values) / sizes

    return losses, w


def evaluate(net, pools, seed):
    start = time.monotonic()
    losses, w = cached(net, pools)
    z = w.clone().requires_grad_()
    base = losses(z)
    items = torch.stack(
        [torch.autograd.grad(l, z, retain_graph=True)[0] for l in base[:168]]
    )
    ref = base.detach().reshape(2, 21, 8).mean(2)
    g = items.reshape(21, 8, -1).mean(1)
    d = -g.mean(0)
    scale = 0.05 / float(d.norm())
    setup = time.monotonic() - start
    for method in ("mean", "pairwise", "joint", "rank32", "rank128"):
        tic = time.monotonic()
        if method == "mean":
            step = d
        elif method == "pairwise":
            step = pairwise(g)
        elif method == "joint":
            step = joint(g, d)
        else:
            q = basis(items, int(method[4:]))
            step = q.T @ (q @ d)
        step = step * scale
        proposed_norm = float(step.norm())
        if proposed_norm > 0.05:
            step = step * (0.05 / proposed_norm)
        require(step.norm() <= 0.05000001, "Radius violation")
        pred = g @ step
        actual = losses(w + step).reshape(2, 21, 8).mean(2) - ref
        require(torch.isfinite(actual).all(), "Invalid loss")
        if method == "joint":
            require(pred.max() < 1e-9, "Unsafe linear step")
        elapsed = time.monotonic() - tic
        for i, k in enumerate(sorted(pools)):
            yield {
                "seed": seed,
                "method": method,
                "skill": k,
                "norm": float(step.norm()),
                "predicted": float(pred[i]),
                "practice": float(actual[0, i]),
                "other_practice": float(actual[1, i]),
                "setup_seconds": setup,
                "method_seconds": elapsed,
            }


def run(bank, root):
    torch.set_num_threads(2)
    pools = practice(bank)
    pins = json.loads(Path("docs/residual/dense512/sources.json").read_text())
    require([p["seed"] for p in pins] == [4201, 4202, 4203], "Bad seeds")
    for p in pins:
        seed = p["seed"]
        path = root / f"dense-{seed}-512-v1" / "slot0.pt"
        require(file_sha256(path) == p["checkpoint"], "Bad checkpoint")
        net = new_model(seed).eval().requires_grad_(False)
        net.load_state_dict(load_checkpoint(path)["weights"])
        require(identity(net) == p["candidate"], "Bad identity")
        yield from evaluate(net, pools, seed)
        require(identity(net) == p["candidate"], "Unexpected mutation")


if __name__ == "__main__":
    rows = list(run(Path(sys.argv[1]), Path(sys.argv[2])))
    out = csv.DictWriter(sys.stdout, list(rows[0]), lineterminator="\n")
    out.writeheader()
    out.writerows(rows)
