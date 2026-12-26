"""Recompute selected value writes for a different request. Packet readers only."""

import argparse
import json
from pathlib import Path
from time import perf_counter

import torch
from torch.nn import functional as F

from sss.suites.ascii_school.reader_crossing import family
from .reader_crossing import batch, bootstrap, decode, intervene, measure, run

POLICIES = ("predicted", "shift", "header", "old", "recipient", "donor", "third", "pair", "placebo")
PAIRS = (("predicted", "cross"), ("predicted", "shift"), ("predicted", "header"), ("predicted", "old"),
         ("recipient", "donor"), ("recipient", "third"), ("pair", "recipient"), ("pair", "placebo"))


def writes(net, query, records, positions):
    """Use six input tokens per write. No other record or answer position."""
    b = len(query)
    if (net.training or not net.packet or query.shape != (b, 2) or records.shape != (b, 4)
            or positions.shape != (b,) or positions.min() < 0 or positions.max() >= 24):
        raise ValueError("Invalid isolated write")
    x = net.token(torch.cat((query, records), 1))+net.role(torch.arange(6))
    x[:, 2:] += net.position(positions)[:, None]
    values = []
    for layer in net.layers:
        heads = layer.heads
        q, k, v = layer.qkv(layer.before(x)).view(b, 6, 3, heads, -1).permute(2, 0, 3, 1, 4)
        values.append(v[:, :, 5])
        if len(values) == 8:
            break
        y = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        x = x+layer.out(y.transpose(1, 2).reshape(b, 6, -1))
        a, z = layer.up(layer.post(x)).chunk(2, -1)
        x = x+layer.down(F.silu(a)*z)
    return torch.stack(values)


def choose(rows, other, item, prior, predicted, policy):
    if policy not in POLICIES:
        raise ValueError("Unknown refresh")
    third = rows[:, :, 0]*2+rows[:, :, 1]-12
    third.scatter_(1, torch.stack((item, prior), 1), 99)
    unrelated = third.argmin(1)
    indices = dict(shift=[(predicted+1) % 24], recipient=[item], donor=[prior], third=[unrelated],
                   pair=[item, prior], placebo=[item, unrelated])
    pick = torch.stack(indices.get(policy, [predicted]), dim=1)
    source = rows if policy == "old" else other
    return pick, source.gather(1, pick[..., None].expand(-1, -1, 4))


def refresh(net, x, item, predicted, policy):
    if len(x) % 4 or x.shape[1:] != (99,) or len(net.layers) != 8:
        raise ValueError("Expected packet quartets")
    ix = torch.arange(len(x))
    donor = ix ^ 3
    rows = x[:, 2:98].reshape(len(x), 24, 4)
    pick, inputs = choose(rows, rows[donor], item, item[donor], predicted, policy)
    if policy in ("pair", "placebo") and (pick[:, 0] == pick[:, 1]).any():
        raise ValueError("Overlapping writes")
    query = x[donor if policy == "header" else ix, :2]
    return replace_records(net, x, pick, inputs, query)


def replace_records(net, x, pick, inputs, query):
    """Intervene at explicit addresses, without consulting the support labels."""
    ix = torch.arange(len(x))
    donor = ix ^ 3
    if (len(x) % 4 or x.shape[1:] != (99,) or len(net.layers) != 8
            or pick.shape not in ((len(x), 1), (len(x), 2)) or query.shape != (len(x), 2)
            or inputs.shape != (*pick.shape, 4)
            or (pick.size(1) == 2 and (pick[:, 0] == pick[:, 1]).any())):
        raise ValueError("Invalid rewrite")
    heads = net.layers[0].heads
    generated = writes(net, query.repeat_interleave(pick.size(1), 0), inputs.reshape(-1, 4),
                       pick.flatten()).reshape(8, len(x), -1, heads, net.token.embedding_dim//heads)
    handles, calls, cache = [], [], []

    def attach(j):
        block = net.layers[j]

        def capture(_, args, output):
            q, k, v = output.view(len(x), -1, 3, heads, generated.size(-1)).permute(2, 0, 3, 1, 4)
            values = v[donor, :, 5:98:4].clone()
            values[ix[:, None], :, pick] = generated[j]
            probs = ((q[:, :, 98:] @ k[:, :, 3:98:4].transpose(-2, -1))*q.size(-1)**-.5).softmax(-1)
            cache.append((probs @ values).transpose(1, 2).flatten(2))

        def change(_, args):
            full, = args
            calls.append((j, full.size(1)))
            return (torch.cat((full[:, :98], cache.pop()), 1),)

        handles.append(block.qkv.register_forward_hook(capture))
        handles.append(block.out.register_forward_pre_hook(change))

    try:
        for j in range(8):
            attach(j)
        result = decode(net, x)
        if cache or calls != [(j, n) for n in (99, 100) for j in range(8)]:
            raise ValueError("Wrong read sequence")
        return result
    finally:
        for h in handles:
            h.remove()


@torch.inference_mode()
def evaluate(net, groups):
    start = perf_counter()
    cases = [x for i, g in enumerate(groups) for x in family(g, i)]
    tokens, truth, support, _ = batch(cases, "cpu")
    shape = (len(groups), 2, 2, 2, 2)
    truth = truth.view(*shape, 2)
    parts = tokens.split(8)
    predicted = torch.cat([net(x)[1][2].argmax(1) for x in parts])
    loc = (predicted == support).view(*shape)
    setup = perf_counter()-start
    scores, flags = {}, {}
    for policy in ("free", "cross", "same", *POLICIES):
        start = perf_counter()
        if policy in POLICIES:
            output = [refresh(net, x, y, z, policy) for x, y, z in zip(
                parts, support.split(8), predicted.split(8), strict=True)]
        else:
            output = [intervene(net, x, policy) for x in parts]
        pred, logits = [torch.cat(t).view(*shape, -1) for t in zip(*output, strict=True)]
        if policy == "free":
            free = pred
        if policy == "same" and not torch.equal(pred, free.flip(3)):
            raise ValueError("Full refresh mismatch")
        if policy == "cross":
            original = pred
        if policy == "header" and not torch.equal(pred, original):
            raise ValueError("Stale writer changed predictions")
        scores[policy], flags[policy] = measure(pred, logits, free, truth, "free" if policy == "free" else "cross")
        scores[policy]["seconds"] = perf_counter()-start
        print(policy, scores[policy]["groups"], round(scores[policy]["seconds"], 2), flush=True)
    changes = {}
    for a, b in PAIRS:
        delta = flags[a].int()-flags[b].int()
        changes[a+"-"+b] = dict(bootstrap(delta.tolist()), retained=int((flags[a] & flags[b]).sum()),
                                gained=int((delta > 0).sum()), lost=int((delta < 0).sum()))
    return dict(selection_s=setup, top=int(loc.sum()), located=int(loc.flatten(1).all(1).sum()),
                scores=scores, changes=changes)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("target", type=Path)
    p.add_argument("seed", type=int)
    p.add_argument("cell", choices=("packet_on", "packet_baseline", "packet_route"))
    p.add_argument("mode")
    p.add_argument("expected")
    a = p.parse_args()
    torch.use_deterministic_algorithms(True)
    result = run(a.root, a.seed, a.cell, a.mode, a.expected, evaluate)
    payload = json.dumps(result, allow_nan=False, separators=(",", ":"))
    if len(payload)+1 > 4_000_000:
        raise ValueError("Oversize result")
    with a.target.open("x") as f:
        print(payload, file=f)
    print(a.seed, a.cell, result["top"], result["total_s"])


if __name__ == "__main__":
    main()
