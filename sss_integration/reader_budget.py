"""Choose a second write using only headers and the first free answer distribution."""

from math import log

import torch

from sss.suites.ascii_school.reader_budget import select
from .reader_refresh import decode, writes
from .reader_retarget import addresses

FITS = ("joint", "state", "request")


def features(x, logits):
    if logits.shape != (len(x), 32) or len(x) % 32 or not logits.isfinite().all():
        raise ValueError("Expected finite first-pass scores in complete graph pairs")
    donor = torch.arange(len(x)) ^ 3
    diff = x[:, :2] != x[donor, :2]
    if not (diff.sum(1) == 1).all():
        raise ValueError("Invalid request pair")
    z = logits.double()
    p = z.softmax(-1)
    gap = z.topk(2, -1).values
    return diff[:, 1].double(), torch.stack(((gap[:, 0]-gap[:, 1])/10, p.amax(-1),
                                             -(p*z.log_softmax(-1)).sum(-1)/log(32)), 1)


def design(kind, bit, state):
    if kind not in FITS:
        raise ValueError("Unknown predictor")
    parts = [torch.ones_like(bit[:, None])]
    if kind != "state":
        parts.append(bit[:, None])
    if kind != "request":
        parts.append(state)
    if kind == "joint":
        parts.append(bit[:, None]*state)
    return torch.cat(parts, 1)


def fit(inputs, gain):
    if gain.shape != inputs[0].shape or not ((gain.abs() <= 1) & (gain == gain.int())).all():
        raise ValueError("Bad signed gains")
    weights = {}
    for kind in FITS:
        a = design(kind, *inputs)
        penalty = torch.eye(a.size(1), dtype=a.dtype)
        penalty[0, 0] = 0
        weights[kind] = torch.linalg.solve(a.T@a+penalty, a.T@gain.double())
    return weights


def decide(inputs, weights):
    bit, state = inputs
    other = torch.arange(len(bit)) ^ 16
    if not torch.equal(bit, bit[other]):
        raise ValueError("Swap must preserve request type")
    scores = {k: design(k, bit, state)@weights[k] for k in FITS}
    scores.update(swapped=design("joint", bit, state[other])@weights["joint"],
                  relation=bit, key=-bit, confidence=-state[:, 0], random=torch.zeros_like(bit))
    if not all(s.isfinite().all() for s in scores.values()):
        raise ValueError("Bad decision scores")
    decisions = {k: torch.tensor(select(v.tolist()), dtype=torch.bool) for k, v in scores.items()}
    # Permute the tiebreak priority with the state to preserve the chosen request type.
    decisions["swapped"] = decisions["joint"][other]
    return decisions, scores


def locate(net, x):
    """Store unmodified donor values while inferring helper scores from the ordinary forward."""
    if not net.packet or net.training or len(net.layers) != 8 or x.shape != (8, 99):
        raise ValueError("Expected eight frozen packet calls")
    banks = []

    def capture(_, args, output):
        banks.append(output.chunk(3, -1)[2][:, 5:98:4].clone())

    hooks = [layer.qkv.register_forward_hook(capture) for layer in net.layers]
    try:
        scores = net(x)[-1][1][:, :, 2]
    finally:
        for h in hooks:
            h.remove()
    if len(banks) != 8:
        raise ValueError("Missing donor")
    return scores, torch.stack(banks, 1)


def revisit(net, x, donor, memory, pick):
    """Execute only selected requests. Use cached donor values on both generation passes."""
    if (len(x) != 8 or pick.shape != (8, 2) or (pick[:, 0] == pick[:, 1]).any()
            or donor.shape != x.shape or memory.shape != (8, 8, 24, net.token.embedding_dim)):
        raise ValueError("Wrong rerun inputs")
    rows = donor[:, 2:98].reshape(8, 24, 4)
    selected = rows[torch.arange(8)[:, None], pick]
    revised = writes(net, x[:, :2].repeat_interleave(2, 0), selected.flatten(0, 1),
                     pick.flatten()).reshape(8, 8, 2, -1)
    calls = []

    def replace(j):
        def hook(_, args, output):
            q, k, v = output.chunk(3, -1)
            values = memory[:, j].clone()
            values[torch.arange(8)[:, None], pick] = revised[j]
            # Only prompt and stop can consume these payload values across records.
            # Later layers overwrite all payloads again. Keys precede payloads.
            v = v.clone()
            v[:, 5:98:4] = values
            calls.append((j, len(q), q.shape[1]))
            return torch.cat((q, k, v), -1)
        return hook

    hooks = [layer.qkv.register_forward_hook(replace(j)) for j, layer in enumerate(net.layers)]
    try:
        result = decode(net, x)
    finally:
        for h in hooks:
            h.remove()
    if calls != [(j, 8, t) for t in (99, 100) for j in range(8)]:
        raise ValueError("Wrong second pass")
    return result
