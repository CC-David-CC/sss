"""Retain matched success flags in memory. Only familiar prompts enter native inference."""

from copy import deepcopy

import torch

from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_signal import FAMILIAR, METRICS, contrasts
from .dnpa_probe import identity
from .dnpa_regularization import full_match
from .reader_route_exchange import programs
from .reader_substeps_keys import paired
from .reader_substeps_order import rng_pins
from .reader_switch_probe import panel


def familiar(composed):
    """Remove BA, including BA views of familiar groups, before calling the model."""
    bank, strata = composed[:2]
    x, op, y, loc = bank[:4]
    groups = {}
    for name, names, idx in programs(bank, strata):
        if name in FAMILIAR:
            groups[name] = idx[:, [names.index(k) for k in ("original", "key", "order")]]
    require(tuple(groups) == FAMILIAR, "Incomplete native programs")
    ids, remap = torch.unique(torch.stack(list(groups.values())), sorted=True, return_inverse=True)
    require(len(ids)*4 == len(x)*3 and len(ids) % 32 == 0
            and not ((x[ids, 1] == 13) & (op[ids] == 12)).any(), "Wrong native requests")
    for name, indices in groups.items():
        orig, key, order = indices.T
        require(torch.equal(key.sort().values, orig.sort().values)
                and (y[orig, 0] != y[key, 0]).all() and torch.equal(y[orig], y[order])
                and (x[indices, 1] == 12+(name[0] == "B")).all()
                and (op[indices] == 12+(name[1] == "B")).all(), "Changed native views")
    return x[ids], op[ids], y[ids], loc[ids], dict(zip(groups, remap, strict=True))


def native_decode(net, x, op, device):
    def forward(tokens, instructions):
        tokens, instructions = tokens.to(device), instructions.to(device)
        layers = net(tokens, instructions)
        logits = layers[-1][0][:, 0]
        symbol = logits.argmax(-1)
        stop = net(tokens, instructions, symbol)[-1][0][:, 1]
        routes = torch.stack([layers[i][2] for i in (1, 2)], 1)
        traces = torch.stack([layers[i][1][:, :, 2] for i in (1, 2)], 1)
        require(all(torch.isfinite(v).all() for v in (logits, stop, routes, traces)),
                "Nonfinite native prediction")
        return torch.stack((symbol, stop.argmax(-1)), 1).cpu(), routes.argmax(-1).cpu(), traces.argmax(-1).cpu()

    parts = [forward(a, b) for a, b in zip(x.split(32), op.split(32), strict=True)]
    return tuple(torch.cat(column) for column in zip(*parts, strict=True))


def native_counts(prediction, target, location, groups):
    replies, ranks, traces = prediction
    scores, masks = {}, {}
    for name, ids in groups.items():
        orig = ids[:, 0]
        symbol, stop = (replies[orig] == target[orig]).T
        correct = (replies[ids] == target[ids]).all(-1)
        masks[name] = correct[:, 0]
        first, second = (ranks[orig] == location[orig]).T
        left, right = (traces[orig] == location[orig]).T
        flags = dict(symbol=symbol, stop=stop, exact=masks[name], first_row=first, second_row=second,
                     joint=first & second, trace_first=left, trace_second=right, three=correct.all(1))
        for i, edit in enumerate(("key", "order"), 1):
            flags[edit+"_both"] = masks[name] & correct[:, i]
            flags[edit+"_flips"] = (replies[orig] != replies[ids[:, i]]).any(1)
        scores[name] = dict(n=len(ids), **{k: int(v.sum()) for k, v in flags.items()})
    return scores, masks


@torch.inference_mode()
def observe(net, opt, prepared, device, previous):
    training = net.training
    pin, saved, states = identity(net), deepcopy(opt.state_dict()), rng_pins(device)
    scores, native, flags, masks = {}, {}, {}, {}
    try:
        net.eval()
        for split, (sample, bank) in prepared.items():
            first = {}
            scores[split], masks[split] = panel(net, sample, device, previous.get(split), first_hits=first)
            x, op, y, loc, indices = bank
            native[split], matched = native_counts(native_decode(net, x, op, device), y, loc, indices)
            ba = masks[split]["BA"]
            flags[split] = dict(b_returned=first["B"], true_a=ba["true"]["original"],
                                path=ba["self_full"]["original"], strict=ba["self_full"]["strict"], **matched)
            f = flags[split]
            require(tuple(f) == METRICS and torch.equal(f["path"], f["b_returned"] & f["true_a"]),
                    "Unaligned handoffs")
    finally:
        net.train(training)
    require(identity(net) == pin and all(p.grad is None for p in net.parameters())
            and full_match(saved, opt.state_dict()) and rng_pins(device) == states,
            "Signal probe changed model, optimizer or random state")
    return dict(model=pin, scores=scores, native=native, rng=list(states)), masks, flags


def transitions(flags, *, schedule=contrasts):
    out = []
    for item in schedule():
        left, right = (flags[item[k]][item["offset"]][item["panel"]][item["metric"]]
                       for k in ("before", "after"))
        require(left.shape == right.shape and left.ndim == 1 and left.dtype == right.dtype == torch.bool,
                "Mismatched flags")
        out.append(dict(**item, **paired(left, right)))
    return out
