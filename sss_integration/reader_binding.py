"""Cross the source of attention and content in one frozen prompt read."""

import argparse
import json
from pathlib import Path

import torch

from sss.suites.ascii_school.structured_teaching import MASK, RELEVANT
from .reader_exchange import EDITS, NAMES, decode, outcome, run
from .reader_residual import bootstrap
from .structured_probe import behavior, controls
from .structured_teaching import batch

BASE = ("sham", "weights", "values", "both", "moved")
ORDER = ("aligned", "offset")


def alignment(x):
    if x.ndim != 2 or len(x) % 2 or x.size(1) != 99:
        raise ValueError("Expected pairs of original prompts")
    rows = x[:, 2:98].reshape(len(x), 24, 4)
    donor = rows.roll(len(x)//2, 0)
    eq = (rows[:, :, None] == donor[:, None]).all(-1)
    if not ((eq.sum(1) == 1).all() and (eq.sum(2) == 1).all()):
        raise ValueError("Rows must form a bijection")
    return eq.long().argmax(-1)


def rearrange(values, packet, mode, positions):
    b, heads, _, width = values.shape
    donor = values.roll(b//2, 0)
    if mode in ("sham", "weights"):
        return values
    if mode in ("values", "both"):
        return donor
    if mode not in ("moved", *ORDER):
        raise ValueError("Unknown arm")
    record = donor if packet else donor[:, :, 2:98]
    record = record.reshape(b, heads, 24, -1)
    if mode in ORDER:
        if positions is None or positions.shape != (b, 24):
            raise ValueError("Missing permutation")
        index = positions[:, None, :, None].expand_as(record)
        record = record.gather(2, index)
    if mode != "aligned":
        record = record.roll(-1, 2)
    if packet:
        return record
    return torch.cat((donor[:, :, :2], record.reshape(b, heads, 96, width), donor[:, :, 98:]), dim=2)


def cross(projection, heads, packet, mode, positions=None):
    b, t, width = projection.shape
    if b % 2 or t not in (99, 100) or width % (3*heads):
        raise ValueError("Wrong forward")
    d = width//(3*heads)
    q, k, v = projection.view(b, t, 3, heads, d).permute(2, 0, 3, 1, 4)
    if packet:
        q, k, v = q[:, :, 98:], k[:, :, 3:98:4], v[:, :, 5:98:4]
    scores = (q @ k.transpose(-2, -1))*d**-.5
    if not packet:
        scores = scores.masked_fill(~torch.ones((t, t), dtype=torch.bool, device=q.device).tril(), -torch.inf)
    w = scores.softmax(-1)
    donor = w.roll(b//2, 0)
    route = donor if mode in ("weights", "both") else w
    values = rearrange(v, packet, mode, positions)
    i = 0 if packet else 98
    native = (w @ v)[:, :, i].reshape(b, -1)
    changed = (route @ values)[:, :, i].reshape(b, -1)
    change = (w-donor)[:, :, i].abs().sum(-1).mean(1)
    scale = (changed-native).norm(dim=1)/native.norm(dim=1).clamp_min(1e-12)
    return native, changed, change, scale


def read(net, x, mode):
    if net.training or len(net.layers) != 8:
        raise ValueError("Expected frozen model")
    positions = alignment(x) if mode in ORDER else None
    layer = net.layers[3]
    saved, readings = [], []

    def capture(module, args, result):
        saved.append(cross(result, layer.heads, net.packet, mode, positions))

    def intervene(module, args):
        native, changed, l1, relative = saved.pop()
        full, = args
        if not torch.allclose(native, full[:, 98], rtol=1e-5, atol=1e-5):
            raise ValueError("Failed read reconstruction")
        if mode == "both" and not torch.allclose(changed, native.roll(len(x)//2, 0), rtol=1e-5, atol=1e-5):
            raise ValueError("Failed complete exchange")
        readings.append((full.size(1), l1, relative))
        patched = full.clone()
        patched[:, 98] = changed
        return (patched,)

    a = layer.qkv.register_forward_hook(capture)
    b = layer.out.register_forward_pre_hook(intervene)
    try:
        generated, logits = decode(net, x)
        if saved or [v[0] for v in readings] != [99, 100]:
            raise ValueError("Incomplete exchange")
        return generated, logits, *readings[0][1:]
    finally:
        a.remove()
        b.remove()


@torch.inference_mode()
def evaluate(net, groups, size=8):
    if net.training or size % 2 or len(groups) % size:
        raise ValueError("Incomplete batch")
    tokens, truth, free = {}, {}, {}
    for name in NAMES:
        tokens[name], truth[name], _, _ = batch([g[name] for g in groups], "cpu")
        free[name] = torch.cat([decode(net, x)[0] for x in tokens[name].split(size)])
    checks = controls(truth)
    blind, _ = decode(net, torch.full_like(tokens["original"][:size], MASK))
    checks["blind"] = behavior({k: blind.repeat(len(groups)//size, 1) for k in NAMES}, truth)
    effects, edits = {}, {}
    for name in EDITS:
        conditions = BASE+ORDER if name == "order" else BASE
        pairs = [torch.cat((a, b)) for a, b in zip(tokens["original"].split(size//2),
                                                  tokens[name].split(size//2), strict=True)]
        base = torch.stack((free["original"], free[name]))
        expected = torch.stack((truth["original"], truth[name]))
        record, flags = {}, {}
        for mode in conditions:
            results = [read(net, x, mode) for x in pairs]
            output, logits, l1, scale = (torch.cat([torch.stack(item.chunk(2)) for item in items], 1)
                                         for items in zip(*results, strict=True))
            if mode == "sham" and not torch.equal(output, base):
                raise ValueError("Changed sham")
            record[mode], flags[mode] = outcome(base, output, logits, expected)
            record[mode].update(l1=l1.double().mean(1).tolist(), relative=scale.double().mean(1).tolist())
        edits[name] = record
        if name in RELEVANT:
            a, b = ("values", "weights") if name == "needed" else ("weights", "values")
            effects[name] = bootstrap((flags[a]-flags[b]).tolist())
        if name == "order":
            for b in ("values", "offset"):
                effects["aligned_minus_"+b] = bootstrap((flags["aligned"]-flags[b]).tolist())
    return dict(controls=checks, free=behavior(free, truth), edits=edits, contrast=effects)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("target", type=Path)
    p.add_argument("seed", type=int, choices=(7311, 7611))
    p.add_argument("cell", choices=("packet_on", "packet_route", "sequence_route",
                                    "packet_baseline", "sequence_baseline"))
    p.add_argument("mode", choices=("single", "new", "repeat"))
    p.add_argument("expected")
    a = p.parse_args()
    torch.use_deterministic_algorithms(True)
    result = run(a.root, a.seed, a.cell, a.mode, a.expected, evaluate)
    with a.target.open("x") as f:
        json.dump(result, f, allow_nan=False, separators=(",", ":"))
    print(a.seed, a.cell, a.mode, result["free"]["groups"], result["contrast"], result["total_s"])


if __name__ == "__main__":
    main()
