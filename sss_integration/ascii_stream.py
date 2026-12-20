"""Measure Q4 block residency independently of activation recomputation."""

import torch
import torch.nn.functional as F
from torch.utils.checkpoint import checkpoint
from sss_integration.ascii_q4 import pack, unpack


class Blocks:
    def __init__(self, net, q4, low, stream):
        self.net = net
        self.q4 = q4
        self.low = low
        self.stream = stream
        self.names = {p: k for k, p in q4.params.items()}
        if q4.mode != "q4-direct" or list(self.names.values()) != ["embed.weight"] + [
            f"layers.{i}.{name}"
            for i, layer in enumerate(net.layers)
            for name, p in layer.named_parameters()
            if p.ndim >= 2
        ]:
            raise ValueError("Expected tied dense Q4 model before packing")
        self.groups = [
            [
                (name, p, self.names[p])
                for name, p in layer.named_parameters()
                if p in self.names
            ]
            for layer in net.layers
        ]

    def open_weight(self, p):
        if p in self.names and p.numel() == 0:
            p.data = unpack(self.q4.codes[self.names[p]])

    def close_weight(self, p):
        if p in self.names:
            self.q4.codes[self.names[p]] = pack(p, self.q4.gen)
            p.data = p.new_empty(0)

    def block(self, i, x, c, s):
        layer = self.net.layers[i]
        if not self.stream:
            return layer(x, c, s)
        values = {}
        for name, p, k in self.groups[i]:
            w = unpack(self.q4.codes[k])
            if torch.is_grad_enabled():
                w.requires_grad_()
                w.register_hook(lambda grad, param=p: self.low.add(param, grad))
            values[name] = w
        return torch.func.functional_call(layer, values, (x, c, s))

    def forward(self, tok):
        net = self.net
        pos = torch.arange(tok.shape[1], device=tok.device)
        angle = pos[:, None] * net.omega
        c, s = angle.cos().bfloat16(), angle.sin().bfloat16()
        x = net.embed(tok).bfloat16()
        with torch.autocast("cuda", dtype=torch.bfloat16, cache_enabled=False):
            for i in range(len(net.layers)):
                x = checkpoint(
                    self.block, i, x, c, s, use_reentrant=True, preserve_rng_state=False
                )
        return F.linear(net.final(x.float()), net.embed.weight)
