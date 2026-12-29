"""Apply one matched reminder gradient before the normal SWITCH clip."""

import gc

import torch
from torch.nn import functional as F

from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_rehearse import reminder
from .reader_ba_long import restore
from .reader_compose import take
from .reader_ordered import update
from .reader_switch_early import check_state
from .structured_continuation import check_split


def advance(net, opt, batch, fields, name, t):
    idx, active = reminder(name, t)
    if idx is None:
        return update(net, opt, batch, "both"), None, False
    net.train()
    x, y = (v[idx] for v in fields)
    logits = net(x, previous=y[:, 0])[-1][0]
    loss = F.cross_entropy(logits.flatten(0, 1), y.flatten())
    grads = torch.autograd.grad(loss, tuple(net.parameters()), allow_unused=True)
    connected = [g for g in grads if g is not None]
    require(connected and torch.stack([torch.isfinite(g).all() for g in connected]).all(),
            "Invalid reminder gradient")
    measured = update(net, opt, batch, "both", extra_grads=grads if active else None)
    return measured, loss.detach(), active


def restart(net, opt, bank, ids, fields, name, device, parent):
    def step(model, optimizer, t):
        advance(model, optimizer, take(bank, ids[t-1]), fields, name, t)

    proof = check_split(net, opt, [1, 2], device, advance=step)
    require(proof["split"] == 1 and proof["step"] == 2, "Wrong split")
    gc.collect()
    restore(net, opt, parent, device)
    check_state(net, opt, device, parent)
    return dict(proof, split=parent["cursor"]+1, step=parent["cursor"]+2)
