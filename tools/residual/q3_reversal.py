"""Isolated signed reversals and coherent shifts on sampled committed Q2 groups."""

import json
import sys
from pathlib import Path

import torch

from sss.records import file_sha256
from sss.suites.ascii_school.residual_report import read, require
from sss_integration.ascii_packed import expand_ternary, expand_three_bit, three_bit
from sss_integration.ascii_school_cuda import load_checkpoint

RULES = ("random-max", "nearest-max", "random-refit", "nearest-refit")


def quant(x, rule, gen):
    require(rule in RULES, "Unknown rule")
    pkt = three_bit(x, gen if rule.startswith("random") else None)
    if rule.endswith("refit"):
        z = (expand_three_bit(pkt) / pkt["scale"]).round()
        scale = (x * z).sum(1, keepdim=True) / z.square().sum(
            1, keepdim=True
        ).clamp_min(1)
        pkt["scale"] = scale.clamp_min(1e-20)
    return expand_three_bit(pkt)


def groups(root, seed):
    ref = read(Path(f"docs/residual/transfer-272/stage-{seed}-ladder-272.json"))
    d = root / "transfer-v2-272" / f"{seed}-ladder-quarter-q4"
    head = read(d / "head.json")
    require(
        head["slot"] in ("slot0", "slot1") and head["round"] == 272,
        "Unexpected boundary",
    )
    path = d / (head["slot"] + ".pt")
    require(
        file_sha256(path) == head["sha256"] == ref["checkpoint"], "Unexpected parent"
    )
    state = load_checkpoint(path)["q4"]
    require(state["rule"] == "nearest-refit", "Unexpected Q2 rule")
    rows = []
    for name, p in sorted(state["codes"].items()):
        count = p["scale"].numel()
        indices = torch.linspace(0, count - 1, min(32, count)).long()
        rows.append(expand_ternary(p).reshape(-1, 32)[indices])
    return expand_three_bit(three_bit(torch.cat(rows)))


def trial(x, seed):
    # Same 64 proposed displacements for each rule, independent rounding stream.
    signs = (
        torch.randint(2, x.shape, generator=torch.Generator().manual_seed(seed)) * 2 - 1
    )
    delta = signs * x.abs().amax(1, keepdim=True) / 192
    for name, direction in (("zero", 0), ("reverse", -1), ("repeat", 1)):
        for label in (*RULES, "nearest-refit+carry", "random-max+carry"):
            rule = label.split("+")[0]
            carry = torch.zeros_like(x)
            g = torch.Generator().manual_seed(seed + 1000)
            w = x
            for i in range(64):
                target = (
                    w + delta * (direction if i % 2 or direction == 0 else 1) + carry
                )
                w = quant(target, rule, g)
                if label.endswith("+carry"):
                    carry = target - w
            shift = delta * 64 if direction == 1 else 0
            err = (w - (x + shift)).norm() / x.norm()
            require(torch.isfinite(err), "Nonfinite drift")
            yield {
                "seed": seed,
                "groups": len(x),
                "pattern": name,
                "rule": label,
                "carry_norm": float(carry.norm() / x.norm()),
                "balance": float((w + carry - (x + shift)).norm() / x.norm()),
                "error": float(err),
                "norm_ratio": float(w.norm() / x.norm()),
                "projection": float(
                    ((w - x) * delta).sum() / (64 * delta.square().sum())
                ),
            }


if __name__ == "__main__":
    torch.set_num_threads(1)
    for seed in (4201, 4202, 4203):
        for r in trial(groups(Path(sys.argv[1]), seed), seed):
            print(json.dumps(r), flush=True)
