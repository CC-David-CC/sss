"""Keep native addressing. Exchange only record values for the two answer positions."""

import argparse
import json
from pathlib import Path
from time import perf_counter

import torch

from sss.suites.ascii_school.reader_crossing import ARMS, DONOR, family
from sss.suites.ascii_school.structured_teaching import MASK
from .reader_exchange import batch, bootstrap, decode, hits, run


def changed(projection, heads, packet, donor, offset):
    b, t, width = projection.shape
    if t not in (99, 100) or width % (3*heads) or donor.shape != (b,):
        raise ValueError("Wrong read")
    d = width//(3*heads)
    q, k, v = projection.view(b, t, 3, heads, d).permute(2, 0, 3, 1, 4)
    if packet:
        q, k, v = q[:, :, 98:], k[:, :, 3:98:4], v[:, :, 5:98:4]
    scores = (q @ k.transpose(-2, -1))*d**-.5
    if not packet:
        scores.masked_fill_(~torch.ones(t, t, dtype=torch.bool).tril(), -torch.inf)
    weights = scores.softmax(-1)
    record = v if packet else v[:, :, 2:98]
    other = record[donor]
    if offset:
        other = other.roll(-1 if packet else -4, 2)
    mixed = other if packet else torch.cat((v[:, :, :2], other, v[:, :, 98:]), 2)

    def read(values):
        return (weights @ values)[:, :, -(t-98):].transpose(1, 2).reshape(b, t-98, -1)

    return read(v), read(mixed)


def intervene(net, tokens, arm, *, isolated=False):
    if (arm not in ARMS or net.training or len(net.layers) != 8 or tokens.shape[1:] != (99,)
            or len(tokens) % (2 if isolated else 4)):
        raise ValueError("Expected complete groups")
    if arm == "free":
        return decode(net, tokens)
    donor = torch.arange(len(tokens)) ^ (int(bool(DONOR[arm])) if isolated else DONOR[arm])
    indices = (3,) if arm == "four" else tuple(range(8))
    calls, handles, pending = [], [], []

    def attach(i):
        block = net.layers[i]

        def capture(_, args, result):
            pending.append(changed(result, block.heads, net.packet, donor, arm == "offset"))

        def apply(_, args):
            full, = args
            native, hybrid = pending.pop()
            if not torch.allclose(full[:, 98:], native, rtol=1e-5, atol=1e-5):
                raise ValueError("Read reconstruction failed")
            calls.append((i, full.size(1)))
            return (torch.cat((full[:, :98], hybrid), 1),)

        handles.append(block.qkv.register_forward_hook(capture))
        handles.append(block.out.register_forward_pre_hook(apply))

    try:
        for j in indices:
            attach(j)
        result = decode(net, tokens)
        if pending or calls != [(j, n) for n in (99, 100) for j in indices]:
            raise ValueError("Missing read")
        return result
    finally:
        for handle in handles:
            handle.remove()


def count(flags):
    return int(flags.sum())


def measure(pred, logits, free, truth, arm):
    # Axis order is family, request edit, order, codebook, request.
    target = truth.flip(3) if DONOR[arm] & 2 else truth
    correct = hits(pred, target)
    flags = correct.flatten(1).all(1)
    source = hits(free, truth)
    eligible = source & source.flip((3, 4))
    labels = target[..., :1]
    margin = logits.gather(-1, labels)-logits.scatter(-1, labels, -torch.inf).amax(-1, keepdim=True)
    stats = dict(groups=count(flags), answers=count(correct), stops=count(pred[..., 1] == target[..., 1]),
                 margin=float(margin.double().mean()), own=count(hits(pred, free)),
                 diagonal=count(hits(pred, free.flip((3, 4)))), sources_correct=count(eligible),
                 given_correct=count(correct & eligible), edits={})
    for name, axis in (("key", 4), ("relation", 4), ("payload", 3), ("order", 2)):
        p, ok = pred, correct
        if axis == 4:
            j = int(name == "relation")
            p, ok = p[:, j:j+1], ok[:, j:j+1]
        a, b = p.unbind(axis)
        stats["edits"][name] = dict(both=count(ok.all(axis)), flips=count(~hits(a, b)))
    return stats, flags


@torch.inference_mode()
def evaluate(net, groups, size=8):
    if size != 8 or not groups:
        raise ValueError("Expected paired quartets")
    items = [x for i, g in enumerate(groups) for x in family(g, i)]
    tokens, answer, _, _ = batch(items, "cpu")
    shape = (len(groups), 2, 2, 2, 2)
    truth = answer.view(*shape, 2)
    target = truth.flip(3)
    blind = decode(net, torch.full_like(tokens[:size], MASK))[0].repeat(len(tokens)//size, 1)
    controls = {key: count(hits(v, target).flatten(1).all(1)) for key, v in dict(
        scan=target, own=truth, diagonal=truth.flip((3, 4)), constant=answer[0].expand_as(truth),
        blind=blind.view_as(truth), shifted=target.roll(1, 0)).items()}
    if (hits(target, truth).any() or hits(target, truth.flip((3, 4))).any()
            or not torch.equal(target, target.flip(2))):
        raise ValueError("Invalid recombination")
    flags, scores = {}, {}
    for arm in ARMS:
        start = perf_counter()
        results = [intervene(net, part, arm) for part in tokens.split(size)]
        output, logits = [torch.cat(parts).view(*shape, -1) for parts in zip(*results, strict=True)]
        if arm == "free":
            free = output
        if arm == "sham" and not torch.equal(output, free):
            raise ValueError("Changed sham")
        if arm == "same" and net.packet and not torch.equal(output, free.flip(3)):
            raise ValueError("Packet replay failed")
        if arm == "cross":
            # Replay a full quartet in two isolated pairs per family.
            for i in range(len(groups)):
                for a, b in ((0, 3), (1, 2)):
                    ix = [16*i+a, 16*i+b]
                    pair, raw = intervene(net, tokens[ix], arm, isolated=True)
                    if not torch.equal(pair, output.reshape(-1, 2)[ix]):
                        raise ValueError("Diagonal pair mismatch")
                    torch.testing.assert_close(raw, logits.reshape(len(tokens), -1)[ix], atol=2e-4, rtol=2e-5)
        scores[arm], flags[arm] = measure(output, logits, free, truth, arm)
        scores[arm]["seconds"] = perf_counter()-start
        print(arm, scores[arm]["groups"], round(scores[arm]["seconds"], 2), flush=True)
    effects = {a+"-"+b: bootstrap((flags[a].int()-flags[b].int()).tolist())
               for a, b in (("cross", "offset"), ("cross", "four"), ("same", "cross"))}
    return dict(scores=scores, controls=controls, effects=effects)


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
    payload = json.dumps(result, allow_nan=False, separators=(",", ":"))
    if len(payload)+1 > 4_000_000:
        raise ValueError("Oversize measurement")
    with a.target.open("x") as f:
        print(payload, file=f)
    print(a.seed, a.cell, result["effects"], result["total_s"])


if __name__ == "__main__":
    main()
