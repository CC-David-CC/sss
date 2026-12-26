"""Matched late answer supervision, noise, smoothing, and uniform targets."""

import argparse
import os
from pathlib import Path

import torch
from torch.nn import functional as F

from sss.suites.ascii_school.reader_address import SEEDS, tables
from sss.suites.ascii_school.reader_depth import CELLS, SIGNALS, STEPS, schedule
from sss.suites.ascii_school.structured_teaching import PAYLOAD, VALUES
from .reader_compose import loss
from .reader_credit import train
from .structured_smoke import clock

METRICS = (*SIGNALS[1:], "random_overlap", *(f"fraction_{i}" for i in range(VALUES)))


def costs(logits, target, draws):
    if target.shape != draws.shape or logits.shape[0] != len(target):
        raise ValueError("Unpaired targets")
    # Keep the full alphabet, including stop, in the denominator.
    logp = logits.log_softmax(-1)
    correct = F.nll_loss(logp, target)
    flat = -logp[:, PAYLOAD:PAYLOAD+VALUES].mean()
    return dict(correct=correct, shift=F.nll_loss(logp, target.roll(1)), uniform=flat,
                random=F.nll_loss(logp, draws), smooth=.9*correct+.1*flat)


def update(net, opt, data, signal):
    x, second, y, loc, match, draws = data
    if second is not None or signal not in SIGNALS:
        raise ValueError("Wrong depth condition")
    net.train()
    opt.zero_grad(set_to_none=True)
    stages = net(x, None, y[:, 0])
    normal, answer, hint, overlap = loss(stages, y, loc, match, "correct")
    target = y[:, 0]
    extra = costs(stages[2][0][:, 0], target, draws)
    objective = normal+sum((.25 if k == signal else 0.)*v for k, v in extra.items())
    objective.backward()
    norm = torch.nn.utils.clip_grad_norm_(net.parameters(), 1., error_if_nonfinite=True)
    opt.step()
    opt.zero_grad(set_to_none=True)
    equal = (target == target.roll(1)).float().mean()
    same = (draws == target).float().mean()
    labels = torch.arange(PAYLOAD, PAYLOAD+VALUES, device=draws.device)
    fractions = (draws[:, None] == labels).float().mean(0)
    return torch.cat((torch.stack((answer, hint, norm, equal, overlap[0], *extra.values(), same)),
                      fractions)).detach()


def run(folder, cell, seed, device, mini=False, stream=None):
    if cell not in CELLS or seed not in SEEDS:
        raise ValueError("Unknown replication")
    start = clock(device)
    ids, draws = schedule(seed)
    return train(folder, cell, device, mini, stream, start, seed, tables(), ids, update, METRICS,
                 readings=STEPS, draws=draws)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--cell", required=True, choices=CELLS)
    p.add_argument("--seed", required=True, type=int, choices=SEEDS)
    p.add_argument("--device", required=True, choices=("cpu", "cuda"))
    p.add_argument("--checkpoint-fd", type=int)
    a = p.parse_args()
    torch.use_deterministic_algorithms(True)
    if a.device == "cuda":
        if torch.cuda.device_count() != 1:
            raise ValueError("One device required")
        torch.cuda.set_per_process_memory_fraction(.65)
    args = a.folder, a.cell, a.seed, a.device
    if a.checkpoint_fd is None:
        run(*args)
    else:
        if a.checkpoint_fd < 3:
            p.error("Use a dedicated descriptor")
        with os.fdopen(a.checkpoint_fd, "wb") as f:
            run(*args, stream=f)


if __name__ == "__main__":
    main()
