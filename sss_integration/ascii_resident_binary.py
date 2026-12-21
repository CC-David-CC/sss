"""Q1 reference with direct group projection and checkpoint-only bit packing."""

import torch

from .ascii_packed import Binary


class ResidentBinary(Binary):
    def __init__(self, net, seed):
        super().__init__(net, seed)
        self.scales = {}

    @torch.no_grad()
    def encode(self, initial=False):
        for key, p in self.params.items():
            if p.dtype != torch.float32 or p.shape[-1] % 32:
                raise ValueError("Expected FP32 groups")
            x = p.reshape(-1, 32)
            scale = x.abs().mean(1, keepdim=True)
            self.scales[key] = scale
            # Adding positive zero maps negative zero to the positive Q1 code.
            p.copy_(torch.copysign(scale, x + 0.0).reshape_as(p))

    def expand(self):
        # The committed values are already resident between updates.
        if self.codes:
            super().expand()
            self.scales = {k: c["scale"] for k, c in self.codes.items()}
            self.codes = {}

    @torch.no_grad()
    def save(self):
        state = super().save()
        packed = {}
        for key, p in self.params.items():
            x = p.reshape(-1, 32)
            scale = self.scales[key]
            if not torch.equal(x.abs(), scale.expand_as(x)):
                raise ValueError("Uncommitted weights")
            b = (~torch.signbit(x)).byte()
            for i in range(3):
                b = b[:, ::2] | (b[:, 1::2] << (1 << i))
            packed[key] = {"shape": list(p.shape), "scale": scale, "data": b}
        return dict(state, codes=packed)
