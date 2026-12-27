"""Paired one-read training with variable access to solved examples.

Run in a dedicated, externally guarded process. This scratch screen reads no
checkpoints. The packet model and existing long-horizon trainer are unchanged.
"""

import argparse
from contextlib import contextmanager
from functools import partial
import gc
import json
from math import log
import os
from pathlib import Path
import resource

import torch
from torch.nn import functional as F

from sss.records import digest
from sss.suites.ascii_school.reader_context import (
    ARMS, DEPTHS, READINGS, SEEDS, WIDTH, order, problem,
)
from sss.suites.ascii_school.structured_teaching import MASK
from .dnpa_probe import identity
from .reader_compose import encode, loss, take
from .reader_substeps import initialized, verify_step
from .structured_smoke import clock


def packed_attention(q, k, v, n, *, width, mask, bias=None):
    b, h, length, d = q.shape
    if n != 24 or length != 100 or b % width:
        raise ValueError("Expected complete packs of one-read examples")

    def join(t):
        return t.transpose(1, 2).reshape(b//width, width*length, h, d).transpose(1, 2)

    scores = (join(q) @ join(k).transpose(-2, -1))*d**-.5
    if bias is not None:
        scores = scores+bias
    probs = scores.masked_fill(~mask, -torch.inf).softmax(-1)
    out = (probs @ join(v)).transpose(1, 2).reshape(b, length, h, d).transpose(1, 2)
    # Probability on the current question's own table, without renormalizing
    # away any attention spent on demonstrations, headers or prior answers.
    rows = probs[:, :, 98::length].reshape(b//width, h, width, width, length)
    local = rows.diagonal(dim1=2, dim2=3).permute(0, 3, 1, 2).reshape(b, h, length)
    routes = local[:, :, 2:98].reshape(b, h, n, 4).sum(-1)
    return out, routes, v[:, :, 5:98:4]


@contextmanager
def packing(net, width, visible, *, local=False):
    """Segment-local role and position embeddings, one shared causal mask."""
    if type(width) is not int or not 1 <= width <= 8:
        raise ValueError("Packing width must be an integer from one through eight")
    if width not in (1, 2, 4, 8) and (net.training or not torch.is_inference_mode_enabled()):
        raise ValueError("Intermediate prefix lengths are inference-only")
    if (net.packet or (visible and width == 1)
            or any("sequence" in vars(layer) for layer in net.layers)):
        raise ValueError("Expected an unpacked causal sequence reader")
    if local and not visible and width != 1:
        raise ValueError("Cannot combine locality and complete masking")
    if width == 1:
        yield
        return
    i = torch.arange(100*width, device=net.token.weight.device)
    mask = i[:, None] >= i[None, :]
    if not visible:
        group = i//100
        mask &= group[:, None] == group[None, :]
    bias = None
    if local:
        from sss.suites.ascii_school.reader_context_cues import GAP_ODDS
        gap = (i[:, None]//100-i[None, :]//100).clamp_min(0)
        bias = gap.to(dtype=net.token.weight.dtype)*(-log(GAP_ODDS))
    try:
        for layer in net.layers:
            layer.sequence = partial(packed_attention, width=width, mask=mask, bias=bias)
        yield
    finally:
        for layer in net.layers:
            del layer.sequence


def advance(net, opt, batch):
    """The native route objective in reader_address, without its local-only hook."""
    x, op, y, loc, match = batch
    if op is not None or len(x) != WIDTH:
        raise ValueError("Only eight one-read queries per update")
    net.train()
    opt.zero_grad(set_to_none=True)
    stages = net(x, None, y[:, 0])
    normal, answer, hints, _ = loss(stages, y, loc, match, "correct")
    route = F.nll_loss(stages[1][2].clamp_min(1.e-12).log(), loc[:, 0])
    objective = normal+.25*route
    objective.backward()
    norm = torch.nn.utils.clip_grad_norm_(net.parameters(), 1., error_if_nonfinite=True)
    opt.step()
    opt.zero_grad(set_to_none=True)
    return torch.stack((answer, hints, route, norm, objective)).detach()


@torch.inference_mode()
def predict(net, bank, width, *, local=False, blocked=False):
    """Return only the final question per pack. Never feed its gold symbol."""
    net.eval()
    x, op, y, _, _ = bank
    if op is not None or len(x) % width:
        raise ValueError("Invalid probe")
    pred, logp = [], []
    # Bound evaluation scratch. Every slice starts at a pack boundary.
    chunk = (32//width)*width
    with packing(net, width, width > 1 and not blocked, local=local and not blocked):
        for start in range(0, len(x), chunk):
            part = x[start:start+chunk]
            prev = torch.full((len(part)//width, width), MASK, device=x.device)
            if width > 1:
                prev[:, :-1] = y[start:start+chunk, 0].reshape(-1, width)[:, :-1]
            logits = net(part, None, prev.flatten())[-1][0][width-1::width, 0]
            symbol = logits.argmax(-1)
            prev[:, -1] = symbol
            last = net(part, None, prev.flatten())[-1][0][width-1::width, 1]
            pred.append(torch.stack((symbol, last.argmax(-1)), 1))
            logp.append(logits.log_softmax(-1))
    return torch.cat(pred), torch.cat(logp)


def measure(net, banks, full, *, local=False):
    reads, outcomes, guesses = {}, {}, {}
    for name, bank in banks.items():
        if not full and name != "none":
            continue
        width = len(bank[0])//len(banks["none"][0])
        pred, logp = predict(net, bank, width, local=local)
        target = bank[2][width-1::width]
        nll = F.nll_loss(logp, target[:, 0], reduction="none")
        correct = pred == target
        exact = correct.all(-1)
        reads[name] = dict(count=len(exact), exact=int(exact.sum()),
                           symbol=int(correct[:, 0].sum()), stop=int(correct[:, 1].sum()),
                           symbol_nll=float(nll.mean()), truth_mass=float((-nll).exp().mean()))
        outcomes[name], guesses[name] = exact, pred[:, 0]
    contrasts = {}
    for name in reads:
        if name == "none":
            continue
        bases = ["none"]
        if name.startswith("related"):
            bases.append("un"+name)
        for base in bases:
            a, b = outcomes[base], outcomes[name]
            contrasts[base+"->"+name] = dict(
                kept=int((a & b).sum()), gained=int((~a & b).sum()),
                lost=int((a & ~b).sum()), neither=int((~a & ~b).sum()),
                changed=int((guesses[base] != guesses[name]).sum()))
    return reads, contrasts, outcomes["none"]


def train(seed, arm, stream, practice, banks, device, *, mini=False):
    if device == "cuda":
        gc.collect()
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats()
    net, opt = initialized(seed, False, device, mini)
    params = sum(p.numel() for p in net.parameters())
    if not mini and params != 30451712:
        raise ValueError("Unexpected reader")
    start_digest = identity(net)
    schedule = torch.tensor(stream, device=device)
    train_s = eval_s = 0.
    history = []
    last = previous = None
    for step in READINGS:
        if step > len(stream):
            break
        if step:
            start = clock(device)
            with packing(net, *ARMS[arm]):
                stats = torch.stack([advance(net, opt, take(practice, schedule[j]))
                                     for j in range(last, step)])
            train_s += clock(device)-start
            verify_step(net, opt, step)
        before = clock(device)
        scores, contrasts, current = measure(net, banks, step == len(stream))
        eval_s += clock(device)-before
        row = dict(step=step, train_s=train_s, eval_s=eval_s, probes=scores, pairs=contrasts)
        if step:
            row.update(dict(zip(("answer_loss", "hint_loss", "route_loss", "grad_norm",
                                 "objective"), stats.mean(0).tolist(), strict=True)))
            row["gained"] = int((~previous & current).sum())
            row["lost"] = int((previous & ~current).sum())
        history.append(row)
        previous, last = current, step
    if last != len(stream) or not last:
        raise ValueError("Incomplete horizon")
    return dict(arm=arm, seed=seed, steps=last, parameters=params, initial=start_digest,
                final=identity(net), train_s=train_s, eval_s=eval_s, readings=history,
                inputs_per_s=last*800/train_s, peak_allocated_B=torch.cuda.max_memory_allocated()
                if device == "cuda" else None, peak_reserved_B=torch.cuda.max_memory_reserved()
                if device == "cuda" else None)


def run(seed, end, arms, device="cuda"):
    start = clock(device)
    if not arms or len(set(arms)) != len(arms) or set(arms)-ARMS.keys():
        raise ValueError("Invalid or repeated packing condition")
    stream = order(seed, end)
    practice, probes, pins = problem()
    encoded = encode(practice, device)
    banks = {k: encode(v, device) for k, v in probes.items()}
    results = []
    for arm in arms:
        result = train(seed, arm, stream, encoded, banks, device)
        if results and result["initial"] != results[0]["initial"]:
            raise ValueError("Mismatched initialization")
        results.append(result)
        print(arm, end, "updates,", round(result["train_s"], 3), "train s,",
              round(result["eval_s"], 3), "eval s,", result["peak_reserved_B"], "reserved B")
    return dict(schema="sss.reader-context.v1", seed=seed, steps=end, order=digest(stream),
                inputs=pins, torch=str(torch.__version__), cuda=torch.version.cuda,
                hardware=torch.cuda.get_device_name(0) if device == "cuda" else "CPU",
                elapsed_s=clock(device)-start, max_rss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                results=results)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("output", type=Path)
    p.add_argument("--seed", type=int, required=True, choices=SEEDS)
    p.add_argument("--end", type=int, required=True, choices=READINGS[1:])
    p.add_argument("--arms", nargs="+", default=list(ARMS), choices=tuple(ARMS))
    args = p.parse_args()
    if (args.output.exists() or not args.output.parent.is_dir() or
            torch.cuda.device_count() != 1 or os.environ.get("CUBLAS_WORKSPACE_CONFIG") != ":4096:8"):
        p.error("Need a new result path, one allocated GPU and CUBLAS_WORKSPACE_CONFIG=:4096:8")
    torch.use_deterministic_algorithms(True)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    torch.cuda.set_per_process_memory_fraction(min(.55, 5*2**30/torch.cuda.get_device_properties(0).total_memory))
    record = run(args.seed, args.end, args.arms)
    body = json.dumps(record, sort_keys=True, allow_nan=False, separators=(",", ":"))+"\n"
    tmp = args.output.with_suffix(args.output.suffix+".partial")
    with tmp.open("x") as f:
        f.write(body)
        f.flush()
        os.fsync(f.fileno())
    os.link(tmp, args.output)
    tmp.unlink()


if __name__ == "__main__":
    main()
