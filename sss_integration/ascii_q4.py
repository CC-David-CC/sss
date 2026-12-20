"""Symmetric Q4 training reference. Matrix codes packed two per byte, FP32 group scales."""

import torch


def pack(t, gen=None):
    if t.dtype != torch.float32 or t.shape[-1] % 32:
        raise ValueError("Expected FP32 rows divisible by 32")
    x = t.detach().reshape(-1, 32)
    scale = x.abs().amax(1, keepdim=True).clamp_min(1e-20) / 7
    z = (x / scale).clamp(-7, 7)
    if gen is None:
        z = z.round()
    else:
        low = z.floor()
        z = low + (torch.rand(z.shape, device=z.device, generator=gen) < z - low)
    u = (z + 8).byte()
    return dict(data=u[:, ::2] | (u[:, 1::2] << 4), scale=scale, shape=list(t.shape))


def unpack(packet):
    b = packet["data"]
    v = torch.stack((b & 15, b >> 4), dim=-1).reshape(-1, 32)
    return ((v.float() - 8) * packet["scale"]).view(packet["shape"])


class Q4:
    def __init__(self, net, mode, seed):
        if mode not in ("q4-master", "q4-direct"):
            raise ValueError("Unknown Q4 mode")
        self.mode = mode
        self.params = {k: p for k, p in net.named_parameters() if p.ndim >= 2}
        self.gen = torch.Generator(device=next(net.parameters()).device).manual_seed(
            seed
        )
        self.master = {}
        self.codes = {}

    @torch.no_grad()
    def encode(self, initial=False):
        for k, p in self.params.items():
            if self.mode == "q4-master":
                self.master[k] = p.detach().clone()
            self.codes[k] = pack(
                p, None if initial or self.mode == "q4-master" else self.gen
            )
            p.data = p.new_empty(0)

    @torch.no_grad()
    def expand(self):
        for k, p in self.params.items():
            p.data = unpack(self.codes[k])

    @torch.no_grad()
    def before_step(self):
        for k, value in self.master.items():
            self.params[k].data = value

    def save(self):
        return dict(
            mode=self.mode,
            master=self.master,
            codes=self.codes,
            rng=self.gen.get_state(),
        )

    def restore(self, state):
        if (
            state["mode"] != self.mode
            or set(state["codes"]) != set(self.params)
            or set(state["master"])
            != (set(self.params) if self.mode == "q4-master" else set())
        ):
            raise ValueError("Wrong Q4 representation")
        self.gen.set_state(state["rng"].cpu())
        self.master = {
            k: v.to(self.params[k].device) for k, v in state["master"].items()
        }
        self.codes = {
            k: {
                a: v.to(self.params[k].device) if torch.is_tensor(v) else v
                for a, v in pkt.items()
            }
            for k, pkt in state["codes"].items()
        }
        self.expand()
