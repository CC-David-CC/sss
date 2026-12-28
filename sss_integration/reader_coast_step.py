"""Apply the intervention between the usual clipping and the AdamW step."""

import math

import torch

from sss.records import digest
from sss.suites.ascii_school.reader_coast import ARMS
from sss.suites.ascii_school.reader_key_rank import require


class Policy:
    """Expose just the two optimizer calls used by reader_ordered.update."""

    @torch.no_grad()
    def __init__(self, net, opt, name):
        require(name in ARMS and isinstance(opt, torch.optim.AdamW), "Unknown optimizer policy")
        self.params = dict(net.named_parameters())
        group, = opt.param_groups
        require([id(p) for p in group["params"]] == [id(p) for p in self.params.values()]
                and set(opt.state) == set(self.params.values()) and not group["amsgrad"],
                "Incomplete AdamW parameter set")
        self.opt, self.name = opt, name
        self.active = digest(list(self.params))
        self.active_count = sum(p.numel() for p in self.params.values())
        # Edit the live, independently restored buffers just once.
        for state in opt.state.values():
            if name in ("decay", "no_first", "reset"):
                state["exp_avg"].zero_()
            if name in ("decay", "reset"):
                state["exp_avg_sq"].zero_()
            if name == "reset":
                state["step"].zero_()

    def zero_grad(self, *, set_to_none):
        self.opt.zero_grad(set_to_none=set_to_none)

    @torch.no_grad()
    def step(self):
        # Check before zeroing anything. A tensor with zero gradient still participates.
        require(all(p.grad is not None for p in self.params.values()), "Missing active gradient")
        if self.name == "frozen":
            return
        if self.name in ("coast", "decay"):
            for p in self.params.values():
                p.grad.zero_()
        self.opt.step()


@torch.no_grad()
def distance(net, parent, *, decay_steps=0):
    """Compare each distinct parameter with its original stored float32 value."""
    lengths, changes = [], []
    for key, p in net.named_parameters():
        original = parent["net"][key]
        require(p.dtype == original.dtype == torch.float32 and p.shape == original.shape,
                "Different parameter format")
        reference = original.to(p.device, copy=True)
        base = reference.double()
        lengths.append(base.square().sum())
        changes.append((p.double()-base).square().sum())
        if decay_steps:
            for _ in range(decay_steps):
                reference.mul_(1.-.0003*.01)
            require(torch.equal(p, reference), "Different decay-only weights")
    length, change = torch.stack([torch.stack(x).sum() for x in (lengths, changes)]).sqrt().tolist()
    require(math.isfinite(length) and math.isfinite(change) and length > 0, "Invalid model norm")
    return length, change
