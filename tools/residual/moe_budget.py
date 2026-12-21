"""Count actual SSS MoE tensors without allocating training weights."""

import csv
import sys

import torch

from sss_integration.ascii_school_cuda import PROFILES, Model


def budget(name):
    depth, width, hidden, experts, k, heads, kv = PROFILES[name]
    if not 1 <= k <= experts or name == "small":
        raise ValueError("MoE profile required")
    with torch.device("meta"):
        net = Model(*PROFILES[name])
    total = sum(p.numel() for p in net.parameters())
    shared = width * (128 + 1) + depth * (
        width * (width + 2 * kv * (width // heads))
        + width * width
        + width * experts
        + 2 * width
    )
    one = 3 * hidden * width * depth
    if total != shared + one * experts:
        raise ValueError("Parameter accounting mismatch")
    weights = [0, 0]
    for t in net.state_dict().values():
        weights[int(weights[0] > weights[1])] += t.numel() * t.element_size()
    if sum(weights) != 4 * total + net.omega.nbytes:
        raise ValueError("Unexpected dtype or buffer")
    return {
        "profile": name,
        "depth": depth,
        "width": width,
        "hidden": hidden,
        "experts": experts,
        "top_k": k,
        "total": total,
        "active": shared + one * k,
        "net0_bytes": weights[0],
        "net1_bytes": weights[1],
        "moment_bytes": 8 * total,
        "checkpoint_tensor_bytes": sum(weights) + 8 * total,
        "training_tensor_bytes": 16 * total,
    }


if __name__ == "__main__":
    rows = [budget(k) for k in PROFILES if k != "small"]
    out = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    out.writeheader()
    out.writerows(rows)
