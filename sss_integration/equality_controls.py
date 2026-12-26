"""Read-only FP32 behavioral and last-position diagnostic for round 16."""

import argparse
import json
from pathlib import Path

import torch
from torch.nn import functional as F

from sss.records import file_sha256
from sss.suites.ascii_school.chat import END_TURN
from sss.suites.ascii_school.equality_controls import (
    RELEVANT, NUISANCE, answer, controls, identity, panel, score,
)
from .ascii_recurrent import repeated
from .ascii_t3_lookup import load


def interventions(families):
    """Change one token to its paired value. Verify a same-token sham separately."""
    x = torch.tensor([[list(p) for p in family] for family in families])
    y = x.roll(-1, 1)
    diff = (x != y).long()
    if not torch.all(diff.sum(-1) == 1):
        raise ValueError("Need a single changed input token")
    def patch(indices):
        return x.scatter(-1, indices, y.gather(-1, indices))
    pos = diff.argmax(-1, keepdim=True)
    sham = (pos + 1) % x.size(-1)
    if not torch.equal(patch(sham), x) or not torch.equal(patch(pos), y):
        raise ValueError("Input intervention changed")
    # Both results are already in this batch. Undo the permutation.
    return patch(pos).roll(1, 1).flatten(0, 1)


def boundary(net, h, families):
    z = net.final(h.float())
    logits = F.linear(z, net.embed.weight)
    if not torch.isfinite(logits).all():
        raise ValueError("Nonfinite first-token scores")
    margin = (logits[:, ord("y")]-logits[:, ord("n")]).reshape(-1, 4)
    votes = logits.argmax(-1).reshape(-1, 4).tolist()
    matched = [[bytes([v]) for v in row] for row in votes]
    targets = [[answer(x)[:1] for x in family] for family in families]
    from sss.evidence_controls import score_groups
    summary = score_groups(targets, matched, relevant=RELEVANT, nuisance=NUISANCE)
    z = F.normalize(z, dim=-1).view(len(families), 4, -1)

    def rms(edges):
        return torch.stack([(z[:, a]-z[:, b]).square().sum(-1)
                            for a, b in edges]).mean().sqrt().item()

    direction = margin * margin.new_tensor([1, -1, 1, -1])
    return dict(first=summary, yes=int((margin > 0).sum()), ties=int((margin == 0).sum()),
                preferred=int((direction > 0).sum()), preferred_groups=int((direction > 0).all(1).sum()),
                signed_margin=direction.mean().item(), relevant_distance=rms(RELEVANT),
                nuisance_distance=rms(NUISANCE))


@torch.no_grad()
def measure(net, families):
    x = interventions(families)
    states = []
    def observe(module, args, out):
        states.append(out[:, -1].clone())
    handle = net.layers[-1].register_forward_hook(observe)
    try:
        logits = repeated(net, x, 3, 1)[:, -1]
    finally:
        handle.remove()
    if len(states) != 3:
        raise ValueError("Expected three readouts")
    torch.testing.assert_close(F.linear(net.final(states[-1].float()), net.embed.weight),
                               logits, rtol=1e-4, atol=1e-4)
    passes = [boundary(net, s, families) for s in states]
    tokens = []
    for step in range(4):
        if step:
            logits = repeated(net, x, 3, 1)[:, -1]
        if not torch.isfinite(logits).all():
            raise ValueError("Nonfinite generation")
        token = logits.argmax(-1, keepdim=True)
        tokens.append(token)
        x = torch.cat((x, token), dim=1)

    def through_stop(row):
        return bytes(row[:row.index(END_TURN)+1] if END_TURN in row else row)
    replies = [[through_stop(row) for row in group]
               for group in torch.cat(tokens, 1).view(-1, 4, 4).tolist()]
    flat = [x for group in replies for x in group]
    return dict(passes=passes, generated=score(families, replies),
                yes=flat.count(b"yes"+bytes([END_TURN])), no=flat.count(b"no"+bytes([END_TURN])))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("copy", type=Path)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--k", type=int, required=True)
    a = p.parse_args()
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    controls()
    families = panel("development")
    net, candidate, checksum = load(a.copy, a.seed, a.k)
    result = measure(net, families)
    if file_sha256(a.copy) != checksum:
        raise ValueError("Changed checkpoint")
    print(json.dumps(dict(seed=a.seed, k=a.k, candidate=candidate, checkpoint=checksum,
                          panel=identity(families), **result), allow_nan=False), flush=True)


if __name__ == "__main__":
    main()
