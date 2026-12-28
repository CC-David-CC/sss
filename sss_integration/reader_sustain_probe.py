"""Score autonomous answers and a two-call interface on the same ordered starts."""

from copy import deepcopy

import torch

from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_signal import FAMILIAR
from sss.suites.ascii_school.reader_sustain import METRICS
from tools.residual.reader_key_verify import EDITS, PROGRAMS
from .dnpa_probe import identity
from .dnpa_regularization import full_match
from .reader_route_exchange import programs
from .reader_signal_probe import native_counts, native_decode
from .reader_substeps_order import rng_pins
from .reader_switch_probe import panel


def aligned(composed):
    """Rows in the single-call and native census must use the same tables and keys."""
    bank, strata = composed[:2]
    x, op, y, loc = bank[:4]
    groups = {}
    for program, names, idx in programs(bank, strata):
        require(tuple(sorted(names)) == tuple(sorted(("original", *EDITS))), "Missing views")
        ids = idx[:, [names.index(k) for k in ("original", *EDITS)]]
        orig = ids[:, 0]
        require(torch.equal(x[orig, 0], torch.arange(12).repeat(len(orig)//12)) and
                (x[orig, 1] == 12+(program[0] == "B")).all() and
                (op[orig] == 12+(program[1] == "B")).all(), "Wrong program or key order")
        for j, edit in enumerate(EDITS, 1):
            same = (y[orig] == y[ids[:, j]]).all(-1)
            require((same == (edit in ("order", "alternative"))).all(), "Wrong answer contrast")
        groups[program] = ids
    require(set(groups) == set(PROGRAMS) and len(x) % 32 == 0, "Incomplete census")
    return x, op, y, loc, groups


def combined(prediction, y, loc, groups):
    compact = {p: ids[:, [0, 1, 1+EDITS.index("order")]] for p, ids in groups.items()}
    scores, hits = native_counts(prediction, y, loc, compact)
    replies = prediction[0]
    for name, ids in groups.items():
        out = replies[ids]
        correct = (out == y[ids]).all(-1)
        strict = correct.all(1)
        hits[name+"_strict"] = strict
        edits = {}
        for j, edit in enumerate(EDITS, 1):
            edits[edit] = dict(both=int((correct[:, 0] & correct[:, j]).sum()),
                               flips=int((out[:, 0] != out[:, j]).any(-1).sum()))
        scores[name].update(strict=int(strict.sum()), edits=edits)
    return scores, hits


def practice_fit(net, practice, device):
    """Only original AA, AB and BB training questions. No edited or omitted prompt."""
    x, op, y = practice[:3]
    require(len(x) == 288 and not ((x[:, 1] == 13) & (op == 12)).any(), "Wrong practice bank")
    reply = native_decode(net, x, op, device)[0]
    hit = (reply == y).all(1)
    scores = {}
    for p in FAMILIAR:
        idx = (x[:, 1] == 12+(p[0] == "B")) & (op == 12+(p[1] == "B"))
        require(int(idx.sum()) == 96, "Unbalanced practice")
        scores[p] = int(hit[idx].sum())
    return scores


@torch.inference_mode()
def observe(net, opt, prepared, practice, device, previous):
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
            native[split], matched = combined(native_decode(net, x, op, device), y, loc, groups)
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
    return dict(model=pin, scores=scores, native=native, rng=list(states), fit=fit), masks, flags
