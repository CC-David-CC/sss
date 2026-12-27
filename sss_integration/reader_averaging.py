"""Bounded scratch timing of two synchronized three-replica AdamW updates.

Use the packet reader, both native row targets and the usual SSS training loss.
Does not load a trained checkpoint, use evaluation data or award any model score.
"""

import argparse
from copy import deepcopy
import gc
import json
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.reader_address import SEEDS
from sss.suites.ascii_school.reader_averaging import PRACTICE, STEPS, WIDTH, draws
from .dnpa_probe import identity
from .reader_compose import encode, loss, take
from .reader_ordered import TARGETS, costs
from .reader_substeps import initialized, verify_step
from .structured_delayed import optimizer
from .structured_smoke import clock

RULES = ("mean_gradient", "mean_delta")
HIGH = 0.0003
LOW = 0.000075
WARMUP = 8


def rate(i):
    if not 0 <= i < STEPS:
        raise ValueError("Invalid step")
    return ((STEPS-1-i)*HIGH + i*LOW)/(STEPS-1)


def backward(net, data):
    x, op, target, loc, match = data
    if x.shape != (WIDTH, 99) or op is None:
        raise ValueError("Need eight two-read examples per replica")
    net.train()
    net.zero_grad(set_to_none=True)
    stages = net(x, op, target[:, 0])
    normal, answer, _, _ = loss(stages, target, loc, match, "correct")
    terms = costs(stages, loc)
    objective = normal + sum((.125 if i in TARGETS["both"] else 0.)*v
                             for i, v in enumerate(terms))
    objective.backward()
    norm = torch.nn.utils.clip_grad_norm_(net.parameters(), 1., error_if_nonfinite=True)
    return torch.stack((answer, norm)).detach()


@torch.no_grad()
def commit(nets, opts, rule):
    """All replicas enter at identical weights, with separately clipped gradients."""
    if (rule not in RULES or len(nets) != 3 or len(opts) != (1 if rule == RULES[0] else 3)
            or len({id(o) for o in opts}) != len(opts)):
        raise ValueError("Wrong replica or optimizer layout")
    groups = list(zip(*(n.parameters() for n in nets), strict=True))
    if rule == "mean_gradient":
        for a, b, c in groups:
            a.grad.add_(b.grad).add_(c.grad).div_(3)
        opts[0].step()
    else:
        base = [a.clone() for a, _, _ in groups]
        for opt in opts:
            opt.step()
        for (a, b, c), old in zip(groups, base, strict=True):
            # Decay is included exactly once in the mean of signed changes.
            a.sub_(old).add_(b.sub_(old)).add_(c.sub_(old)).div_(3).add_(old)
    for a, b, c in groups:
        b.copy_(a)
        c.copy_(a)
    for net in nets:
        net.zero_grad(set_to_none=True)


def replicas(seed, rule, device, mini=False):
    if rule not in RULES or seed not in SEEDS:
        raise ValueError("Unknown condition")
    net, opt = initialized(seed, True, device, mini)
    nets = (net, deepcopy(net), deepcopy(net))
    opts = (opt,) if rule == "mean_gradient" else (opt, optimizer(nets[1]), optimizer(nets[2]))
    return nets, opts


def step(nets, opts, rule, banks, i):
    lr = rate(i)
    for opt in opts:
        opt.param_groups[0]["lr"] = lr
    span = slice(i*WIDTH, (i+1)*WIDTH)
    stats = [backward(net, take(bank, span)) for net, bank in zip(nets, banks, strict=True)]
    commit(nets, opts, rule)
    return torch.stack(stats)


def run(seed, rule):
    torch.use_deterministic_algorithms(True)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    device = "cuda"
    data = draws(seed)
    bank_pin = digest([[r.inputs() for r in view] for view in data])
    gc.collect()
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    banks = [encode(view, device) for view in data]
    nets, opts = replicas(seed, rule, device)
    params = sum(p.numel() for p in nets[0].parameters())
    if params != 30451712 or any(p.dtype != torch.float32 for p in nets[0].parameters()):
        raise ValueError("Unexpected model")
    initial = identity(nets[0])
    events = []
    start = clock(device)
    for i in range(STEPS):
        if i == WARMUP:
            mark = clock(device)
        events.append(step(nets, opts, rule, banks, i))
    end = clock(device)
    allocated = torch.cuda.max_memory_allocated()
    reserved = torch.cuda.max_memory_reserved()
    for net, opt in zip(nets[:len(opts)], opts, strict=True):
        verify_step(net, opt, STEPS)
    final = identity(nets[0])
    trace = torch.stack(events).cpu()
    if (not torch.isfinite(trace).all() or initial == final
            or any(identity(n) != final for n in nets[1:])
            or not all(torch.isfinite(p).all() for p in nets[0].parameters())):
        raise ValueError("Invalid or unsynchronized output")
    return dict(schema="sss.reader-averaging.capacity.v1", seed=seed, rule=rule,
                torch=str(torch.__version__), cuda=torch.version.cuda,
                gpu=torch.cuda.get_device_name(0), parameters=params, replicas=3,
                practice=PRACTICE, draws=bank_pin, initial=initial, final=final,
                steps=STEPS, warmup=WARMUP, microbatch=WIDTH, high=HIGH, low=LOW,
                total_s=end-start, steady_s=end-mark, allocated_bytes=allocated,
                reserved_bytes=reserved, clipped=int((trace[:, :, 1] > 1).sum()),
                first_answer_loss=float(trace[0, :, 0].mean()),
                last_answer_loss=float(trace[-1, :, 0].mean()))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("seed", type=int, choices=SEEDS)
    p.add_argument("rule", choices=RULES)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    if torch.cuda.device_count() != 1 or args.output.exists():
        p.error("Select one GPU and a fresh output path")
    torch.cuda.set_per_process_memory_fraction(.55)
    record = run(args.seed, args.rule)
    # Only a verified, complete run earns a result file.
    tmp = args.output.with_name(args.output.name+".partial")
    with tmp.open("x") as f:
        json.dump(record, f, sort_keys=True, allow_nan=False)
        f.write("\n")
    tmp.rename(args.output)


if __name__ == "__main__":
    main()
