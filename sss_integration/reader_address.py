"""Practice-only field credit on independent single-operation tables."""

import argparse
import os
from pathlib import Path

import torch
from torch.nn import functional as F

from sss.suites.ascii_school.reader_address import CELLS, SEEDS, order, tables
from .reader_compose import loss
from .reader_credit import train
from .structured_smoke import clock


def metrics(packet):
    targets = ("route",) if packet else ("route", "payload", "relation")
    return tuple(k+s for k in targets for s in ("", "_shift"))


def fields(projection, heads):
    """Read the same prompt probabilities as Block.sequence, including outside mass."""
    b, t, width = projection.shape
    if t != 100 or width % (3*heads):
        raise ValueError("Expected the practice forward")
    d = width//(3*heads)
    q, k, _ = projection.view(b, t, 3, heads, d).permute(2, 0, 3, 1, 4)
    scores = (q @ k.transpose(-2, -1))*d**-.5
    mask = torch.ones(t, t, dtype=torch.bool, device=q.device).tril()
    probs = scores.masked_fill(~mask, -torch.inf).softmax(-1)
    return probs[:, :, 98, 2:98].reshape(b, heads, 24, 4)


def observe(net, x, previous):
    captured = []
    layer = net.layers[3]

    def record(module, args, result):
        captured.append(fields(result, layer.heads))

    if net.packet:
        stages = net(x, None, previous)
    else:
        hook = layer.qkv.register_forward_hook(record)
        try:
            stages = net(x, None, previous)
        finally:
            hook.remove()
    routes = {"route": stages[1][2]}
    if not net.packet:
        values, = captured
        if not torch.allclose(values.sum(-1).mean(1), routes["route"], rtol=1e-5, atol=1e-7):
            raise ValueError("Different native probabilities")
        means = values.mean(1)
        routes.update(payload=means[:, :, 3], relation=means[:, :, 1])
    return stages, routes


def costs(routes, row):
    result = {}
    for name, probs in routes.items():
        logp = probs.clamp_min(1.e-12).log()
        result[name] = F.nll_loss(logp, row)
        result[name+"_shift"] = F.nll_loss(logp, row.roll(1))
    return result


def update(net, opt, data, signal):
    x, second, y, loc, match = data
    if second is not None or signal not in ("baseline", *metrics(net.packet)):
        raise ValueError("Unknown address condition")
    net.train()
    opt.zero_grad(set_to_none=True)
    stages, routes = observe(net, x, y[:, 0])
    normal, answer, hint, overlap = loss(stages, y, loc, match, "correct")
    extra = costs(routes, loc[:, 0])
    objective = normal+sum((.25 if k == signal else 0.)*v for k, v in extra.items())
    objective.backward()
    norm = torch.nn.utils.clip_grad_norm_(net.parameters(), 1., error_if_nonfinite=True)
    opt.step()
    opt.zero_grad(set_to_none=True)
    equal = (y[:, 0] == y[:, 0].roll(1)).float().mean()
    return torch.stack((answer, hint, norm, equal, overlap[0], *extra.values())).detach()


def run(folder, cell, seed, device, mini=False, stream=None):
    if seed not in SEEDS or cell not in CELLS:
        raise ValueError("Invalid replication")
    return train(folder, cell, device, mini, stream, clock(device), seed, tables(), order(seed),
                 update, metrics(cell.startswith("packet")))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--cell", choices=CELLS, required=True)
    p.add_argument("--seed", type=int, choices=SEEDS, required=True)
    p.add_argument("--device", choices=("cpu", "cuda"), required=True)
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
            p.error("Use a dedicated checkpoint descriptor")
        with os.fdopen(a.checkpoint_fd, "wb") as stream:
            run(*args, stream=stream)


if __name__ == "__main__":
    main()
