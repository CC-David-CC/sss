"""Perturb a repeated internal block. All examples are synthetic development probes."""

import csv
import json
import sys
from pathlib import Path

import torch
import torch.nn.functional as F

from .delayed_memory import (
    file_sha256,
    identity,
    load_checkpoint,
    new_model,
    require,
    variants,
)


def step(mode, h, base, layer, c, s):
    if mode == "fixed":
        return base + 0.5 * (h - base)
    y = layer(h, c, s)
    if mode == "learned":
        return y
    require(mode == "damped", "Bad treatment")
    # Per-position gain uses causal input and candidate magnitudes only.
    g = base.norm(dim=-1, keepdim=True).clamp_min(1e-8)
    gain = g / (g + (y - base).norm(dim=-1, keepdim=True))
    return base + gain * (y - base)


def recovery(ratios):
    require(
        len(ratios) == 9
        and abs(ratios[0] - 1) < 1e-5
        and all(0 <= x < float("inf") for x in ratios),
        "Invalid trace",
    )
    return next((i for i in range(1, 9) if max(ratios[i:]) <= 0.05), None)


@torch.no_grad()
def measure(net, case, mode):
    ids, mask = case
    prefix = ids[: mask.index(1)]
    target = prefix.split(b"Key ")[-1][:9]
    pos = prefix.index(target + b"=") + 10
    x = torch.tensor([list(prefix)])
    phase = torch.arange(len(prefix))[:, None] * net.omega
    c, s = phase.cos(), phase.sin()
    h = net.embed(x)
    for layer in net.layers[:3]:
        h = layer(h, c, s)
    base = h.clone()
    pair = base.repeat(2, 1, 1)
    pair[1, pos] += (
        0.01 * base[0, pos].norm() * F.normalize(base[0, pos].roll(1), dim=0)
    )
    initial = (pair[1] - pair[0]).norm()
    require(initial > 0, "No perturbation")
    ratios = [1.0]
    for _ in range(8):
        pair = step(mode, pair, base, net.layers[3], c, s)
        ratios.append(float((pair[1] - pair[0]).norm() / initial))
    for layer in net.layers[4:]:
        pair = layer(pair, c, s)
    z = F.linear(net.final(pair[:, -1]), net.embed.weight)
    require(torch.isfinite(z).all(), "Invalid logits")
    return dict(
        end=ratios[-1],
        peak=max(ratios),
        settle=recovery(ratios),
        logit_gap=float((z[1] - z[0]).norm()),
        changed=int(z[1].argmax() != z[0].argmax()),
        **{f"t{i}": v for i, v in enumerate(ratios)},
    )


def run(root):
    torch.set_num_threads(2)
    items = list(variants(1))
    pins = json.loads(Path("docs/residual/dense512/sources.json").read_text())
    require([p["seed"] for p in pins] == [4201, 4202, 4203], "Bad seeds")
    for p in pins:
        seed = p["seed"]
        path = root / f"dense-{seed}-512-v1" / "slot0.pt"
        require(file_sha256(path) == p["checkpoint"], "Bad checkpoint")
        net = new_model(seed).eval().requires_grad_(False)
        net.load_state_dict(load_checkpoint(path)["weights"])
        require(identity(net) == p["candidate"], "Bad identity")
        for name in ("early", "middle", "late"):
            for i, case in enumerate([v for k, v in items if k == name]):
                for mode in ("fixed", "learned", "damped"):
                    row = measure(net, case, mode)
                    if mode == "fixed":
                        require(
                            max(abs(row[f"t{j}"] - 0.5**j) for j in range(9)) < 0.0002,
                            "Bad reference",
                        )
                    yield dict(seed=seed, position=name, item=i, mode=mode, **row)
        require(identity(net) == p["candidate"], "Weight mutation")


if __name__ == "__main__":
    rows = list(run(Path(sys.argv[1])))
    require(len(rows) == 54, "Missing probe")
    out = csv.DictWriter(sys.stdout, list(rows[0]), lineterminator="\n")
    out.writeheader()
    out.writerows(rows)
