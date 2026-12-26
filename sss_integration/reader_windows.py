"""Change the evidence stream seen by the prompt for any subset of four windows."""

import argparse
import json
from math import comb
from pathlib import Path
from time import perf_counter

import torch

from .reader_exchange import EDITS, NAMES, batch, behavior, bootstrap, controls, decode, outcome, run


def boundaries(mask):
    """A causal prefix continues on its current side until the next transition."""
    if type(mask) is not int or not 0 <= mask < 16:
        raise ValueError("Wrong subset")
    return tuple(2*j for j in range(4) if (mask ^ (mask << 1)) & (1 << j))


def hybrid(net, tokens, mask):
    if net.training or len(net.layers) != 8 or tokens.shape[1:] != (99,) or len(tokens) % 2:
        raise ValueError("Expected paired assessment")
    calls, handles = [], []
    turns = boundaries(mask)

    def switch(layer, args):
        x, n, packet, patch = args
        if n != 24 or patch is not None or x.size(1) not in (99, 100):
            raise ValueError("Bad prefix")
        calls.append((layer, x.size(1)))
        prefix = x[:, :98].roll(len(x)//2, 0)
        return torch.cat((prefix, x[:, 98:]), 1), n, packet, patch

    try:
        for j in turns:
            handles.append(net.layers[j].register_forward_pre_hook(switch))
        values = decode(net, tokens)
        if calls != [(net.layers[j], n) for n in (99, 100) for j in turns]:
            raise ValueError("Wrong switch history")
        return values
    finally:
        for handle in handles:
            handle.remove()


def transitions(flags):
    edges, effects = [], []
    if set(flags) != set(range(16)):
        raise ValueError("Missing subset")
    for j in range(4):
        total = 0.
        for source, before in flags.items():
            target = source | (1 << j)
            if source == target:
                continue
            delta = flags[target]-before
            lost, gained = int((delta < 0).sum()), int((delta > 0).sum())
            total += (gained-lost)/(4*comb(3, source.bit_count()))
            edges.append(dict(source=source, target=target, gained=gained, lost=lost))
        effects.append(total)
    if abs(sum(effects)-float((flags[15]-flags[0]).sum())) > 1e-7:
        raise ValueError("Wrong decomposition")
    return edges, effects


@torch.inference_mode()
def evaluate(net, groups, size=8):
    if size < 2 or size % 2:
        raise ValueError("Incomplete pair")
    tokens, truth, free = {}, {}, {}
    for key in NAMES:
        x, truth[key], _, _ = batch([g[key] for g in groups], "cpu")
        tokens[key] = x
        free[key] = torch.cat([decode(net, part)[0] for part in x.split(size)])
    counts = behavior(free, truth)
    checks = controls(truth)
    flags, readings = {}, []
    for mask in range(16):
        start = perf_counter()
        scores, ok = {}, []
        for key in EDITS:
            base = torch.stack((free["original"], free[key]))
            expected = torch.stack((truth["original"], truth[key]))
            outputs, logits = [], []
            for a, b in zip(tokens["original"].split(size//2), tokens[key].split(size//2), strict=True):
                pred, raw = hybrid(net, torch.cat((a, b)), mask)
                outputs.append(torch.stack(pred.chunk(2)))
                logits.append(torch.stack(raw.chunk(2)))
            guesses = torch.cat(outputs, 1)
            if mask in (0, 15) and not torch.equal(guesses, base if mask == 0 else base.flip(0)):
                raise ValueError("Generation control failed")
            scores[key], both = outcome(base, guesses, torch.cat(logits, 1), expected)
            ok.append(both)
        flags[mask] = torch.stack(ok).amin(0)
        readings.append(dict(mask=mask, edits=scores, joint=int(flags[mask].sum()),
                             seconds=perf_counter()-start))
        print("window", mask, readings[-1]["joint"], round(readings[-1]["seconds"], 2), flush=True)
    edges, effects = transitions(flags)
    primary = {f"{left}-{right}": bootstrap((flags[left]-flags[right]).tolist())
               for left, right in ((6, 2), (6, 4), (3, 12))}
    return dict(free=counts, controls=checks, readings=readings, transitions=edges,
                contributions=effects, primary=primary)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("target", type=Path)
    p.add_argument("seed", type=int)
    p.add_argument("cell")
    p.add_argument("mode")
    p.add_argument("expected")
    a = p.parse_args()
    torch.use_deterministic_algorithms(True)
    result = run(a.root, a.seed, a.cell, a.mode, a.expected, evaluate)
    payload = json.dumps(result, separators=(",", ":"), allow_nan=False)
    if len(payload)+1 > 4_000_000:
        raise ValueError("Oversize result")
    with a.target.open("x") as f:
        print(payload, file=f)
    print(a.seed, a.cell, result["primary"], result["total_s"])


if __name__ == "__main__":
    main()
