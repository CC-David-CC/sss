"""Q3-only error feedback after AdamW, using the existing packed stochastic codec."""

import torch

from sss.suites.ascii_school.residual_report import require

from .ascii_packed import ThreeBit, expand_three_bit, three_bit


class CarryThree(ThreeBit):
    def __init__(self, net, seed):
        super().__init__(net, seed)
        self.errors = {}
        self.updates = 0

    @torch.no_grad()
    def encode(self, initial=False):
        require(not initial or not self.codes, "Repeated conversion")
        require(
            initial or self.codes.keys() == self.errors.keys() == self.params.keys(),
            "Missing carry",
        )
        for name, p in self.params.items():
            target = p.detach() if initial else p.detach() + self.errors[name]
            packet = three_bit(target, None if initial else self.gen)
            self.codes[name] = packet
            self.errors[name] = (
                torch.zeros_like(p) if initial else target - expand_three_bit(packet)
            )
            p.data = p.new_empty(0)
        self.updates += int(not initial)

    def save(self):
        return dict(super().save(), carry_v1=self.errors, carry_steps=self.updates)

    def restore(self, state):
        errors = state.get("carry_v1")
        count = state.get("carry_steps")
        require(
            isinstance(errors, dict)
            and errors.keys() == self.params.keys()
            and type(count) is int
            and count >= 0,
            "Missing Q3 feedback state",
        )
        for name, p in self.params.items():
            e = errors[name]
            require(
                isinstance(e, torch.Tensor)
                and e.dtype == torch.float32
                and e.shape == p.shape
                and torch.isfinite(e).all().item(),
                "Invalid carry",
            )
        super().restore(state)
        self.errors = {
            k: e.to(self.params[k].device).clone() for k, e in errors.items()
        }
        self.updates = count
