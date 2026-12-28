"""Train a two-operation learner by teaching the first and second native reads."""

import argparse
import os
from pathlib import Path

import torch
from torch.nn import functional as F

from sss.suites.ascii_school.reader_address import SEEDS, tables
from sss.suites.ascii_school.reader_ordered import CELLS, FOLDS, SIGNALS, order
from .reader_compose import loss
from .reader_credit import train
from .structured_smoke import clock

METRICS = ("second_overlap", "both_overlap", "repeat", "first", "second",
           "moved_first", "moved_second", "second_at_four", "first_at_six")
TARGETS = {"answer": (), "trace": (), "both": (0, 1), "shift": (2, 3),
           "first": (0,), "second": (1,), "reversed": (4, 5), "native": (0, 1)}


def costs(stages, loc):
    if len(stages) != 4 or loc.size(1) != 2:
        raise ValueError("Need two locations and four stages")
    a, b = loc.unbind(1)
    left, right = [stages[j][2].clamp_min(1.e-12).log() for j in (1, 2)]
    return tuple(F.nll_loss(weights, y) for weights, y in (
        (left, a), (right, b), (left, a.roll(1)), (right, b.roll(1)), (left, b), (right, a)))


def update(net, opt, data, signal, *, extra_grads=None):
    x, op, y, loc, match = data
    if op is None or signal not in SIGNALS:
        raise ValueError("Invalid two-operation arm")
    net.train()
    opt.zero_grad(set_to_none=True)
    stages = net(x, op, y[:, 0])
    teacher = "off" if signal in ("native", "answer") else "correct"
    normal, answer, helper, overlap = loss(stages, y, loc, match, teacher)
    terms = costs(stages, loc)
    objective = normal+sum((.125 if i in TARGETS[signal] else 0.)*v for i, v in enumerate(terms))
    objective.backward()
    if extra_grads is not None:
        # Rehearsal shares the composition step and its single global clip.
        for param, grad in zip(net.parameters(), extra_grads, strict=True):
            if grad is not None:
                if param.grad is None or grad.shape != param.shape or grad.requires_grad:
                    raise ValueError("Unexpected rehearsal gradient")
                param.grad.add_(grad)
    norm = torch.nn.utils.clip_grad_norm_(net.parameters(), 1., error_if_nonfinite=True)
    opt.step()
    opt.zero_grad(set_to_none=True)
    same = (y[:, 0] == y[:, 0].roll(1)).float().mean()
    joint = (loc == loc.roll(1, 0)).all(1).float().mean()
    repeat = (loc[:, 0] == loc[:, 1]).float().mean()
    return torch.stack((answer, helper, norm, same, *overlap.unbind(), joint, repeat, *terms)).detach()


def run(folder, cell, seed, fold, device, mini=False, stream=None):
    if seed not in SEEDS or cell not in CELLS or fold not in FOLDS:
        raise ValueError("Unknown rotation")
    return train(folder, cell, device, mini, stream, clock(device), seed, tables(), order(seed),
                 update, METRICS, omitted=FOLDS[fold])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--cell", required=True, choices=CELLS)
    p.add_argument("--seed", required=True, type=int, choices=SEEDS)
    p.add_argument("--fold", required=True, choices=FOLDS)
    p.add_argument("--device", required=True, choices=("cpu", "cuda"))
    p.add_argument("--checkpoint-fd", type=int)
    a = p.parse_args()
    torch.use_deterministic_algorithms(True)
    if a.device == "cuda":
        if torch.cuda.device_count() != 1:
            raise ValueError("One device required")
        torch.cuda.set_per_process_memory_fraction(.65)
    args = a.folder, a.cell, a.seed, a.fold, a.device
    if a.checkpoint_fd is None:
        run(*args)
    else:
        if a.checkpoint_fd < 3:
            p.error("Use a dedicated descriptor")
        with os.fdopen(a.checkpoint_fd, "wb") as f:
            run(*args, stream=f)


if __name__ == "__main__":
    main()
