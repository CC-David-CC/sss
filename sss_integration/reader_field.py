"""Reassign the learned mass inside each record at one frozen read."""

import argparse
import json
from pathlib import Path
from time import perf_counter

import torch

from .reader_exchange import NAMES, hits, run
from .reader_residual import bootstrap
from .structured_probe import behavior, controls
from .structured_teaching import batch

FIELDS = ("source", "relation", "destination", "payload")
MODES = ("free", "sham", *FIELDS, "moved")


def resolve(projection, heads, packet, mode):
    """Reproduce the native head read and redistribute only its within-row mass."""
    b, t, width = projection.shape
    if t not in (99, 100) or mode not in MODES[1:] or width % (3*heads):
        raise ValueError("Unexpected attention input")
    d = width//(3*heads)
    q, k, v = projection.view(b, t, 3, heads, d).permute(2, 0, 3, 1, 4)
    values = v[:, :, 2:98].reshape(b, heads, 24, 4, d)
    # Keep the native matrix shapes on both forwards. A single-query matmul
    # can accumulate in a different order from the two-query stop forward.
    if packet:
        keys = k[:, :, 3:98:4]
        weights = ((q[:, :, 98:] @ keys.transpose(-2, -1))*d**-.5).softmax(-1)
        native = weights @ values[:, :, :, 3]
        outside = torch.zeros_like(native)
        fields = weights.new_zeros(b, heads, 24, 4)
        fields[:, :, :, 3] = weights[:, :, 0]
    else:
        mask = torch.ones(t, t, dtype=torch.bool, device=q.device).tril()
        raw = (q @ k.transpose(-2, -1))*d**-.5
        causal = raw.masked_fill(~mask, -torch.inf).softmax(-1)
        native = (causal @ v)[:, :, 98:99]
        attention = causal[:, :, 98:99]
        outside = attention[:, :, :, :2] @ v[:, :, :2] + attention[:, :, :, 98:99] @ v[:, :, 98:99]
        fields = attention[:, :, :, 2:98].reshape(b, heads, 24, 4)
        weights = fields.sum(-1).unsqueeze(2)
    if mode == "sham":
        edited = native
    else:
        field = values[:, :, :, 3].roll(-1, 2) if mode == "moved" else values[:, :, :, FIELDS.index(mode)]
        edited = outside+weights @ field
    return native[:, :, 0].reshape(b, -1), edited[:, :, 0].reshape(b, -1), fields.mean(1)


def read(net, x, mode):
    if net.training or len(net.layers) != 8 or mode not in MODES:
        raise ValueError("Need frozen reader")
    layer = net.layers[3]
    hooks, cache, fields = [], [], []

    def capture(module, args, result):
        if cache:
            raise ValueError("Unused projection")
        cache.append(resolve(result, layer.heads, net.packet, mode))

    def edit(module, args):
        value, = args
        native, edited, mass = cache.pop()
        if not torch.allclose(native, value[:, 98], atol=1e-5, rtol=1e-5):
            raise ValueError("Different read")
        fields.append(mass)
        if mode == "sham":
            return args
        out = value.clone()
        out[:, 98] = edited
        return (out,)

    try:
        if mode != "free":
            hooks.append(layer.qkv.register_forward_hook(capture))
            hooks.append(layer.out.register_forward_pre_hook(edit))
        first = net(x)
        logits = first[-1][0][:, 0]
        symbol = logits.argmax(-1)
        final = net(x, symbol)
        stop = final[-1][0][:, 1].argmax(-1)
        if mode != "free":
            if len(fields) != 2 or cache:
                raise ValueError("Missing read")
            for stage, mass in zip((first, final), fields, strict=True):
                if not torch.allclose(stage[1][2], mass.sum(-1), atol=1e-5, rtol=1e-5):
                    raise ValueError("Row totals differ")
        return torch.stack((symbol, stop), 1), logits, fields[0] if fields else None
    finally:
        for h in hooks:
            h.remove()


def paired(left, right):
    return dict(retained=int((left & right).sum()), gained=int((left & ~right).sum()),
                lost=int((right & ~left).sum()), **bootstrap((left.int()-right.int()).tolist()))


@torch.inference_mode()
def evaluate(net, groups, size=8):
    cases = [g[k] for k in NAMES for g in groups]
    tokens, labels, support, _ = batch(cases, "cpu")
    n = len(groups)
    truth = dict(zip(NAMES, labels.split(n), strict=True))
    answers, records, strict = {}, {}, {}
    for mode in MODES:
        start = perf_counter()
        items = [read(net, x, mode) for x in tokens.split(size)]
        elapsed = perf_counter()-start
        decoded = torch.cat([p for p, _, _ in items])
        logits = torch.cat([s for _, s, _ in items])
        answers[mode] = decoded
        if mode == "sham" or (mode == "payload" and net.packet):
            if not torch.equal(decoded, answers["free"]):
                raise ValueError("Failed identity check")
        if mode == "sham":
            weights = torch.cat([f for _, _, f in items])[:n]
            total = weights.sum(1).double().mean(0)
            chosen = weights[torch.arange(n), support[:n]].double().mean(0)
            payloads = tokens[:n, 5:98:4]
            same = payloads[torch.arange(n), (support[:n]+1) % 24] == labels[:n, 0]
            mass = dict(fields=FIELDS, all_rows=total.tolist(), support=chosen.tolist(),
                        outside=float(1-total.sum()), moved_matches=int(same.sum()))
        output = dict(zip(NAMES, decoded.split(n), strict=True))
        strict[mode] = hits(decoded, labels).view(len(NAMES), n).all(0)
        gold = labels[:, :1]
        margin = logits.gather(1, gold)-logits.scatter(1, gold, -torch.inf).amax(1, keepdim=True)
        records[mode] = dict(score=behavior(output, truth), seconds=elapsed,
                             margin={k: float(v.double().mean()) for k, v in zip(NAMES, margin.split(n), strict=True)})
    return dict(controls=controls(truth), mass=mass, records=records,
                payload_minus={k: paired(strict["payload"], v) for k, v in strict.items() if k != "payload"})


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("target", type=Path)
    p.add_argument("cell")
    p.add_argument("expected")
    a = p.parse_args()
    torch.use_deterministic_algorithms(True)
    result = run(a.root, 7611, a.cell, "single", a.expected, assessment=evaluate)
    with a.target.open("x") as f:
        json.dump(result, f, allow_nan=False, separators=(",", ":"))
    print(a.cell, result["mass"], {k: v["score"]["groups"] for k, v in result["records"].items()},
          result["total_s"])


if __name__ == "__main__":
    main()
