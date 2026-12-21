"""Fit a character decoder and key matcher on separate synthetic practice tables."""

import csv
import sys
from pathlib import Path

import torch

from sss.suites.ascii_school.chat import transcript
from sss.suites.ascii_school.exercises import SYMBOLS, labels, one, rand, word
from tools.residual.query_readout import run
from tools.residual.row_match import affinities, extract, masked, require


def group(split, index):
    rng = rand(f"match-copy-v1/{split}/{index}")
    keys = labels(rng, 6)
    values = [c + word(rng, 5, SYMBOLS) for c in rng.sample(SYMBOLS, 6)]
    body = "\n".join(f"{k}={v}" for k, v in zip(keys, values, strict=True))
    return [
        transcript(
            one(
                "lookup",
                f"Read the value next to {k}. Give it exactly.\n" + body,
                v,
                [],
            )
        )
        for k, v in zip(keys, values, strict=True)
    ]


def decode(features, targets):
    x = features.double().flatten(0, 2)
    a = x[: targets.numel()]
    center = a.mean(0)
    a = a - center
    k = a.T @ a
    y = torch.nn.functional.one_hot(targets.flatten(), 128).double()
    weights = torch.linalg.solve(
        k + torch.eye(len(k), dtype=k.dtype) * 0.1 * k.diag().mean(), a.T @ y
    )
    return ((x[len(a) :] - center) @ weights).argmax(-1).reshape(-1, 6, 6)


def measure(net, groups, **kwargs):
    practice = [group("practice", i) for i in range(36)]
    fresh = [group("fresh", i) for i in range(48)]
    data = practice + fresh
    require(
        len({masked(d[: m.index(1)]) for g in data + groups for d, m in g})
        == len(data + groups),
        "Repeated table",
    )
    query, ref, i, j = extract(net, data)
    values = torch.stack([ref[i, j + t] for t in range(1, 7)], 2)

    def answers(items):
        return torch.tensor([[list(d[m.index(1) : -1]) for d, m in g] for g in items])

    decoded = decode(values, answers(practice))
    train = torch.arange(len(data) * 6) < len(practice) * 6
    r = affinities(torch.cat([ref[i, j - 2], ref[i, j - 1]], -1), train)
    for mode, q in [("single", query), ("difference", query - ref[:, -1:])]:
        scores = affinities(q, train) @ r.transpose(1, 2)
        chosen = scores.argmax(-1)
        result = decoded[torch.arange(len(fresh))[:, None], chosen]
        truth = answers(fresh)
        yield {
            "mode": mode,
            "questions": chosen.numel(),
            "rows": int((chosen == torch.arange(6)).sum()),
            "decoder_exact": int((decoded == truth).all(-1).sum()),
            "exact": int((result == truth).all(-1).sum()),
            "characters": int((result == truth).sum()),
        }


if __name__ == "__main__":
    results = list(run(Path(sys.argv[1]), int(sys.argv[2]), probe=measure))
    w = csv.DictWriter(sys.stdout, fieldnames=list(results[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(results)
