"""Measure caller-assisted BA on the same observations as the free reader."""

from copy import deepcopy

import torch

from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_rehearse import ASSISTED, METRICS, OFFSETS
from tools.residual.reader_key_verify import EDITS
from .dnpa_probe import identity
from .dnpa_regularization import full_match
from .reader_signal_probe import native_decode
from .reader_substeps_order import rng_pins
from .reader_sustain_probe import combined, practice_fit
from .reader_switch_probe import panel


def rewrite(x, op):
    """Choose independently on each actual view, before seeing any response."""
    require(x.ndim == 2 and x.shape[1] == 99 and op.shape == (len(x),), "Bad request bank")
    change = (x[:, 1] == 13) & (op == 12)
    tokens, second = x.clone(), op.clone()
    tokens[change, 1] ^= 1
    tokens[change, 3:98:4] ^= 1
    second[change] ^= 1
    return tokens, second


def assistance(direct, assisted, target, location):
    """All tensors in table/key order, with the original followed by its edits."""
    (reply, rank), (new, route) = direct, assisted
    shape = (96, len(EDITS)+1, 2)
    require(all(x.shape == shape for x in (reply, rank, new, route, target, location)),
            "Missing intervention views")
    before, after = [(out == target).all(-1) for out in (reply, new)]
    observed = (rank[:, 0] == location[:, 0]).all(1)
    one, two = (route[:, 0] == location[:, 0]).T
    exact = after[:, 0]
    edits = {edit: dict(both=int((exact & after[:, i]).sum()),
                        flips=int((new[:, 0] != new[:, i]).any(1).sum()))
             for i, edit in enumerate(EDITS, 1)}
    paired = {}
    for name, a, b in (("exact", before[:, 0], exact), ("strict", before.all(1), after.all(1))):
        paired[name] = dict(kept=int((a & b).sum()), gained=int((~a & b).sum()),
                            lost=int((a & ~b).sum()))
    scores = dict(exact=int(exact.sum()), strict=int(after.all(1).sum()), first=int(one.sum()),
                  second=int(two.sum()), both_rows=int((one & two).sum()),
                  rows_and_exact=int((one & two & exact).sum()), edits=edits, paired=paired)
    return dict(direct_rows_and_exact=int((before[:, 0] & observed).sum()), to_ab=scores)


def compare(net, device, bank, direct):
    x, op, target, location, groups = bank
    ids = groups["BA"]
    other = native_decode(net, *rewrite(x, op), device)
    def selected(output):
        return output[0][ids], output[1][ids]
    return assistance(selected(direct), selected(other), target[ids], location[ids])


@torch.inference_mode()
def observe(net, opt, prepared, practice, device, previous, offset):
    require(offset in OFFSETS, "Unexpected probe offset")
    assisted = {}
    training = net.training
    pin, saved, states = identity(net), deepcopy(opt.state_dict()), rng_pins(device)
    scores, native, flags, masks = {}, {}, {}, {}
    try:
        net.eval()
        fit = practice_fit(net, practice, device)
        for split, (sample, bank) in prepared.items():
            first = {}
            scores[split], masks[split] = panel(net, sample, device, previous.get(split), first_hits=first)
            x, op, y, loc, groups = bank
            singles = sample[1]
            left = sample[6][0][groups["BA"][:, 0]]
            original = sample[5]
            require(torch.equal(left, original[singles[original, 1] == 13]), "Unaligned first calls")
            direct = native_decode(net, x, op, device)
            native[split], matched = combined(direct, y, loc, groups)
            if offset in ASSISTED:
                assisted[split] = compare(net, device, bank, direct)
            ba = masks[split]["BA"]
            f = dict(b_returned=first["B"], true_a=ba["true"]["original"],
                     path=ba["self_full"]["original"], strict=ba["self_full"]["strict"], **matched)
            require(set(f) == set(METRICS) and torch.equal(f["path"], f["b_returned"] & f["true_a"]),
                    "Unaligned handoffs")
            flags[split] = {m: f[m] for m in METRICS}
    finally:
        net.train(training)
    require(identity(net) == pin and all(p.grad is None for p in net.parameters())
            and full_match(saved, opt.state_dict()) and rng_pins(device) == states,
            "Changed state during assessment")
    return dict(model=pin, scores=scores, native=native, rng=list(states), fit=fit, assisted=assisted), masks, flags
