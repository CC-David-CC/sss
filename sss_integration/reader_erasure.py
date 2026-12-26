"""Separate erasing a previous selection from rewriting its value."""

import torch

from .reader_budget import decode, writes
from .reader_retarget import addresses

ACTIONS = ("single", "zero", "mean", "dual", "sham", "zero_offset", "mean_offset",
           "dual_offset", "sham_offset", "current", "early", "late")


def modify(memory, pick, replacements, action):
    """Construct the same value bank for generation of both answer and stop."""
    if (action not in ACTIONS or memory.ndim != 4 or memory.shape[:3] != (8, 8, 24)
            or replacements.shape != (8, 8, 2, memory.size(-1))
            or pick.shape != (8, 2) or pick.min() < 0 or pick.max() >= 24
            or (pick[:, 0] == pick[:, 1]).any()):
        raise ValueError("Invalid erasure")
    idx = torch.arange(8)
    first, second = pick.unbind(1)
    result = memory.clone()
    result[idx, :, first] = replacements[:, :, 0]
    kind = action.removesuffix("_offset")
    if kind == "zero":
        result[idx, :, second] = 0
    elif kind == "mean":
        keep = torch.ones(8, 24, dtype=torch.bool).scatter_(1, pick, False)
        result[idx, :, second] = memory.transpose(1, 2)[keep].view(8, 22, 8, -1).mean(1)
    elif kind in ("dual", "sham"):
        result[idx, :, second] = replacements[:, :, 1]
    elif kind == "current":
        result[idx, :, first] = 0
    elif kind in ("early", "late"):
        cut = slice(0, 4) if kind == "early" else slice(4, 8)
        result[idx, cut, second] = 0
    return result


def intervene(net, x, ranks, banks, action):
    ix = torch.arange(8)
    donor = ix ^ 3
    pick = addresses(ranks, "offset" if action.endswith("_offset") else "dual")
    records = x[donor, 2:98].reshape(8, 24, 4)[ix[:, None], pick]
    headers = x[:, :2].repeat_interleave(2, 0)
    if action.startswith("sham"):
        headers[1::2] = x[donor, :2]
    new = writes(net, headers, records.flatten(0, 1), pick.flatten()).reshape(8, 8, 2, -1)
    memory = modify(banks[donor], pick, new.transpose(0, 1), action)
    calls = []

    def attach(layer):
        def replace(_, args, output):
            q, k, v = output.chunk(3, -1)
            v = v.clone()
            v[:, 5:98:4] = memory[:, layer]
            calls.append((layer, q.size(1)))
            return torch.cat((q, k, v), -1)
        return replace

    hooks = [block.qkv.register_forward_hook(attach(j)) for j, block in enumerate(net.layers)]
    try:
        result = decode(net, x)
    finally:
        for hook in hooks:
            hook.remove()
    if calls != [(j, n) for n in (99, 100) for j in range(8)]:
        raise ValueError("Wrong generation calls")
    return result
