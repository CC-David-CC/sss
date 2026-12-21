"""Factorial test of rounding and scale fitting in the Q1 to Q2 stage."""

import torch

from .ascii_packed import Ternary, ternary

RULES = ("nearest-max", "nearest-refit", "random-max", "random-refit")


def encode_group(t, rule, gen):
    """Assign codes at the old absmax rule. Optionally refit amplitude after assignment."""
    if rule not in RULES:
        raise ValueError("Unknown Q2 rule")
    if rule == "nearest-max":
        return ternary(t)
    if t.dtype != torch.float32 or t.shape[-1] % 32:
        raise ValueError("Expected FP32 groups")
    x = t.detach().reshape(-1, 32)
    a = x.abs()
    peak = a.amax(1, keepdim=True).clamp_min(1e-20)
    if rule.startswith("random"):
        if gen is None:
            raise ValueError("Missing rounding RNG")
        keep = torch.rand(x.shape, device=x.device, generator=gen) < a / peak
        z = x.sign() * keep
    else:
        z = (x / peak).round()
    scale = peak
    if rule.endswith("refit"):
        # With fixed z in {-1,0,+1}, the least-squares scale is <x,z>/<z,z>.
        active = z != 0
        n = active.sum(1, keepdim=True)
        scale = torch.where(
            n > 0, (a * active).sum(1, keepdim=True) / n.clamp_min(1), peak
        )
    v = (z + 1).byte()
    b = v[:, ::2] | (v[:, 1::2] << 2)
    return {
        "data": b[:, ::2] | (b[:, 1::2] << 4),
        "scale": scale,
        "shape": list(t.shape),
    }


class Screen(Ternary):
    def __init__(self, net, seed, rule):
        super().__init__(net, seed)
        if rule not in RULES:
            raise ValueError("Unknown Q2 rule")
        self.rule = rule

    @torch.no_grad()
    def encode(self, initial=False):
        if initial:
            # The zero-update conversion always uses the original lossless mapping.
            return super().encode(initial=True)
        for key, p in self.params.items():
            self.codes[key] = encode_group(p, self.rule, self.gen)
            p.data = p.new_empty(0)

    def save(self):
        return {**super().save(), "rule": self.rule}

    def restore(self, state):
        if state.get("rule") != self.rule:
            raise ValueError("Changed Q2 rule")
        super().restore(state)
