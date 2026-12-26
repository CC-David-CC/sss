"""Small relation controllers for frozen 30M readers. No table is used for practice."""

import argparse
from copy import deepcopy
import json
from pathlib import Path
from time import monotonic

import torch
from torch import nn
from torch.nn import functional as F

from sss.records import digest
from sss.suites.ascii_school.reader_commands import (
    ARMS, EXAMPLES, PRACTICE, SEEDS, STEPS, answer, assess,
)
from .dnpa_probe import identity


def features(cases, arm):
    if arm not in ARMS:
        raise ValueError("Unknown arm")
    symbol = F.one_hot(torch.tensor([(x, y) for _, x, y in cases]), 12).flatten(1)
    symbols = symbol.repeat_interleave(2, dim=0).float()
    bits = torch.tensor([c for c, _, _ in cases]).repeat_interleave(2, dim=0).float()
    role = torch.eye(2).repeat(len(cases), 1)
    if arm == "local":
        bits *= role
    if arm == "blind":
        symbols.zero_()
    return torch.cat([symbols, bits, role], 1)


def targets(shift):
    return torch.tensor([answer(c, (x+shift) % 12, (y+shift) % 12)
                         for c, x, y in PRACTICE]).flatten()


def fit(seed, arm):
    start = monotonic()
    torch.manual_seed(seed)
    net = nn.Sequential(nn.Linear(28, 32), nn.Tanh(), nn.Linear(32, 2))
    if sum(p.numel() for p in net.parameters()) != 994:
        raise ValueError("Bad controller size")
    x = features(PRACTICE, arm)
    y = targets(int(arm == "shift"))
    labels = targets(0)
    opt = torch.optim.AdamW(net.parameters(), lr=.03, betas=(.9, .95), weight_decay=.01)
    history = []
    for step in range(STEPS[-1]+1):
        logits = net(x)
        loss = F.cross_entropy(logits, y)
        if step in STEPS:
            history.append((step, loss.item(), int((logits.argmax(1) == y).sum()),
                            deepcopy(net).eval().requires_grad_(False), monotonic()-start))
        if step == STEPS[-1]:
            break
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
    trained = monotonic()
    # Only after the final optimizer step can an assessment feature be constructed.
    inputs = features(EXAMPLES, arm)
    rows = []
    for step, loss, correct, frozen, elapsed in history:
        pin = identity(frozen)
        pairs = frozen(inputs).argmax(1).view(-1, 2)
        if (identity(frozen) != pin or int((pairs[:432].flatten() == y).sum()) != correct):
            raise ValueError("Frozen table mismatch")
        pred = pairs.tolist()
        rows.append(dict(step=step, loss=loss, correct=correct, model=pin,
                         elapsed=elapsed, decisions=digest(pred), **assess(pred)))
    return dict(seed=seed, arm=arm, labels_equal=int((labels == y).sum()), rows=rows,
                train_s=trained-start, total_s=monotonic()-start, private_table=pred)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    a = p.parse_args()
    torch.use_deterministic_algorithms(True)
    torch.set_num_threads(1)
    with a.out.open("x") as f:
        for seed in SEEDS:
            for arm in ARMS:
                run = fit(seed, arm)
                print(json.dumps(dict(run, torch=str(torch.__version__)), allow_nan=False), file=f, flush=True)
                print(seed, arm, run["labels_equal"], [(r["practice"]["both"], r["withheld"]["both"])
                                                       for r in run["rows"]], round(run["total_s"], 3))


if __name__ == "__main__":
    main()
