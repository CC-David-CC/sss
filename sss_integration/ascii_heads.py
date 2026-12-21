"""Training-only auxiliary signals and observation hooks on the actual SSS dense layer."""

import math
from contextlib import contextmanager

import torch

from sss.suites.ascii_school.attention import LAYER, MATRIX, WEIGHT, annotations, depth
from sss.suites.ascii_school.residual_report import require


@contextmanager
def observe(net):
    outputs = []
    hook = net.layers[LAYER].qkv.register_forward_hook(
        lambda m, x, out: outputs.append(out)
    )
    try:
        yield outputs
    finally:
        hook.remove()
        outputs.clear()


@contextmanager
def mute(net, index):
    """Remove one head's vector just before the shared output projection."""
    require(type(index) is int and 0 <= index < 8, "No such head")
    layer = net.layers[LAYER]

    def zero(_module, inputs):
        (x,) = inputs
        result = x.clone()
        result[:, :, index * layer.h : (index + 1) * layer.h] = 0
        return (result,)

    hook = layer.o.register_forward_pre_hook(zero)
    try:
        yield
    finally:
        hook.remove()


def distribution(net, qkv, j):
    """Replay one causal query, with the model's rotation, head layout and scale."""
    layer = net.layers[LAYER]
    b, t, _ = qkv.shape
    h, d, g = layer.h, layer.d, layer.g
    require(
        0 <= j < t and d // h == 8 and 8 % g == 0 and qkv.dtype == torch.float32,
        "Unexpected GQA layout or precision",
    )
    q, k, _ = qkv[:, : j + 1].split((d, g * h, g * h), -1)
    angle = torch.arange(j + 1, device=qkv.device)[:, None] * net.omega

    def rot(x):
        l, r = x.reshape(b, j + 1, -1, h).transpose(1, 2).chunk(2, -1)
        return torch.cat(
            (l * angle.cos() - r * angle.sin(), l * angle.sin() + r * angle.cos()), -1
        )

    scores = rot(q)[:, :, -1:] @ rot(k).repeat_interleave(8 // g, 1).transpose(-1, -2)
    return (scores.squeeze(2) / math.sqrt(h)).log_softmax(-1)


def aligned(net, captured, pairs, shuffled=False):
    labels = [annotations(p, shuffled) for p in pairs]
    j = labels[0][0]
    require(
        all(pos == j and 0 <= k < l < v < pos for pos, (k, l, v) in labels),
        "Invalid causal labels",
    )
    logp = distribution(net, captured, j)
    indices = torch.tensor([target for _, target in labels], device=logp.device)
    selected = logp.gather(-1, indices[:, None, :].expand(-1, 8, -1))
    return logp, selected


def statistics(logp, selected):
    """Per-query, headwise values. Entropies are measured in nats."""
    p = logp.exp()
    entropy = -(p * logp).sum(-1)
    key = -selected[:, :, :2].mean(-1)
    val = -selected[:, :, 2]
    middle = torch.logaddexp(logp[:, :, None, :], logp[:, None, :, :]) - math.log(2)
    js = (
        -(middle.exp() * middle).sum(-1)
        - (entropy[:, :, None] + entropy[:, None, :]) / 2
    )
    return {
        "entropy": entropy,
        "key_ce": key,
        "key_kl": key - math.log(2),
        "value_ce": val,
        "key_mass": selected[:, :, :2].exp().sum(-1),
        "value_mass": (-val).exp(),
        "cross_entropy": -(p @ logp.transpose(-1, -2)),
        "js": js.clamp_min(0),
    }


def objective(arm, selected, assignment=None):
    """A fixed total supervision weight per example across the active targets."""
    require(arm not in ("J", "K"), "Row objective requires all candidates")
    require(len(selected) == depth(arm), "Loop count changed")
    if arm in ("A", "H"):
        return None
    keys = -selected[0 if arm == "F" else -1][:, :, :2].mean(-1)
    values = -selected[-1][:, :, 2]
    if arm == "B":
        return keys[:, 1]
    if arm in ("C", "L"):
        return values[:, 2]
    if arm == "E":
        require(
            assignment is not None and assignment.shape == (56,),
            "Missing learned assignment",
        )
        heads = torch.tensor(MATRIX, device=keys.device)
        return (
            (keys[:, heads[:, 0]] + values[:, heads[:, 1]]) / 2
        ) @ assignment.softmax(0)
    return (keys[:, 1] + values[:, 2]) / 2


class Supervision:
    def __init__(self, net, arm, captured, assignment):
        self.net, self.arm, self.captured, self.assignment = (
            net,
            arm,
            captured,
            assignment,
        )
        self.totals = []

    def __call__(self, batch, count):
        pairs = [p for _, p in batch]
        require(
            count > 0 and len(self.captured) == depth(self.arm),
            "Unexpected activation count",
        )
        if self.arm in ("J", "K"):
            logp, _ = aligned(self.net, self.captured[0], pairs)
            self.captured.clear()
            cost = row_loss(logp, pairs, self.arm == "K")
            self.totals.append(cost.detach().sum())
            return WEIGHT * cost.sum() * 7 / count
        scores = [
            aligned(self.net, q, pairs, self.arm in ("G", "L"))[1]
            for q in self.captured
        ]
        self.captured.clear()
        cost = objective(self.arm, scores, self.assignment)
        if cost is None:
            return 0.0
        self.totals.append(cost.detach().sum())
        # Seven labels per practice example, even for a split microbatch.
        return WEIGHT * cost.sum() * 7 / count


def row_loss(logp, pairs, shifted):
    """Compare head 2 at the first value byte of all six candidate rows."""
    labels = [annotations(p, shifted) for p in pairs]
    starts = [p[0].index(b"\n") + 4 for p in pairs]
    require(
        logp.shape == (len(pairs), 8, labels[0][0] + 1)
        and all(
            j + 1 == logp.shape[-1] and v in range(s, s + 60, 10) and s + 50 < j
            for (j, (_, _, v)), s in zip(labels, starts, strict=True)
        ),
        "Invalid value layout",
    )
    offsets = torch.tensor(starts, device=logp.device)[:, None] + 10 * torch.arange(
        6, device=logp.device
    )
    targets = torch.tensor(
        [(v - s) // 10 for (_, (_, _, v)), s in zip(labels, starts, strict=True)],
        device=logp.device,
    )
    return torch.nn.functional.cross_entropy(
        logp[:, 2].gather(1, offsets), targets, reduction="none"
    )
