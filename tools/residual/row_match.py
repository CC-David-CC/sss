"""Fit a development-only correspondence between query and row states."""

import csv
import sys
from pathlib import Path

import torch

from tools.residual.query_readout import credit, masked, oracle, require


def affinities(features, train):
    x = features.double().flatten(0, 1)
    x = x - x[train].mean(0)
    a = x[train]
    k = a @ a.T
    reg = 0.1 * k.diag().mean().clamp_min(1e-16)
    return torch.linalg.solve(
        k + reg * torch.eye(len(k), dtype=k.dtype), a @ x[~train].T
    ).T.reshape(-1, 6, len(a))


def match(query, rows):
    require(
        query.shape[:2] == rows.shape[:2]
        and query.shape[1] == 6
        and len(query) >= 8
        and len(query) % 4 == 0,
        "Invalid tables",
    )
    folds = torch.arange(len(query)).repeat_interleave(6) % 4
    for fold in range(4):
        train = folds != fold
        q = affinities(query, train)
        r = affinities(rows, train)
        z = q @ r.transpose(1, 2)
        require(torch.isfinite(z).all(), "Invalid matching scores")
        yield z


@torch.no_grad()
def extract(net, groups):
    for group in groups:
        oracle(group)
    prompts = [d[: m.index(1)] for g in groups for d, m in g]
    references = [masked(p) for p in prompts[::6]]
    x = torch.tensor([list(p) for p in prompts + references])
    offsets = [
        [i for i, c in enumerate(p) if c == 61 and i >= 3 and p[i - 3] == 10]
        for p in references
    ]
    require(all(len(ii) == 6 for ii in offsets), "Expected six delimiters")
    states = []
    handle = net.layers[2].register_forward_hook(
        lambda mod, args, out: states.append(out[:, -1].float().clone())
    )
    try:
        for batch in x[: len(prompts)].split(24):
            net(batch)
    finally:
        handle.remove()
    query = torch.cat(states).reshape(len(groups), 6, -1)
    states.clear()
    handle = net.layers[2].register_forward_hook(
        lambda mod, args, out: states.append(out.float().clone())
    )
    try:
        for batch in x[len(prompts) :].split(12):
            net(batch)
    finally:
        handle.remove()
    ref = torch.cat(states)
    i = torch.arange(len(groups))[:, None]
    j = torch.tensor(offsets)
    return query, ref, i, j


def measure(net, groups, **kwargs):
    query, ref, i, j = extract(net, groups)
    for source, rows in [
        ("equal", ref[i, j]),
        ("pair", torch.cat([ref[i, j - 2], ref[i, j - 1]], -1)),
    ]:
        for mode, q in [("single", query), ("difference", query - ref[:, -1:])]:
            scores = list(match(q, rows))
            yield {
                "layer": 3,
                "source": source,
                "mode": mode,
                "queries": len(groups) * 6,
                "hits": sum(map(credit, scores)),
                "wrong_link": sum(credit(z.roll(1, -1)) for z in scores),
            }


if __name__ == "__main__":
    from tools.residual.query_readout import run

    results = list(run(Path(sys.argv[1]), int(sys.argv[2]), probe=measure))
    w = csv.DictWriter(sys.stdout, fieldnames=list(results[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(results)
