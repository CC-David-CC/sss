"""Whole-model research codecs. BF16 Adam moments and transient FP32 arithmetic."""

import torch
from .ascii_q4 import Q4, pack, unpack
from .ascii_low_state import LowState


def binary(t):
    if t.dtype != torch.float32 or t.shape[-1] % 32:
        raise ValueError("Expected FP32 groups")
    x = t.detach().reshape(-1, 32)
    b = (x >= 0).byte()
    for _ in range(3):
        b = b[:, ::2] | (b[:, 1::2] << (1 << _))
    return dict(shape=list(t.shape), scale=x.abs().mean(1, keepdim=True), data=b)


def expand_binary(packet):
    b = packet["data"]
    if b.ndim != 2 or b.shape[1] != 4:
        raise ValueError("Expected 32 packed signs")
    for shift in (4, 2, 1):
        b = torch.stack((b & ((1 << shift) - 1), b >> shift), -1).reshape(len(b), -1)
    return ((b.float() * 2 - 1) * packet["scale"]).view(packet["shape"])


class Binary(Q4):
    def __init__(self, net, seed):
        super().__init__(net, "q4-direct", seed)
        self.mode = "q1-direct"

    @torch.no_grad()
    def encode(self, initial=False):
        for k, p in self.params.items():
            self.codes[k] = binary(p)
            p.data = p.new_empty(0)

    @torch.no_grad()
    def expand(self):
        for k, p in self.params.items():
            p.data = expand_binary(self.codes[k])


def gradient_pack(t, bits):
    if bits == 4:
        return pack(t)
    if bits != 8 or t.shape[-1] % 32 or t.dtype != torch.float32:
        raise ValueError("Invalid gradient")
    x = t.reshape(-1, 32)
    scale = x.abs().amax(1, keepdim=True).clamp_min(1e-20) / 127
    return dict(
        data=(x / scale).round().clamp(-127, 127).to(torch.int8),
        scale=scale,
        shape=list(t.shape),
    )


def gradient_read(item):
    if item["data"].dtype == torch.int8:
        return (item["data"].float() * item["scale"]).view(item["shape"])
    return unpack(item)


class PackedSums(LowState):
    def __init__(self, opt, bits, *, fresh=False):
        if bits not in (4, 8):
            raise ValueError("Invalid accumulator precision")
        super().__init__(opt, False, True, fresh=fresh)
        self.bits = bits

    @torch.no_grad()
    def add(self, p, grad):
        value = grad.float()
        if p in self.acc:
            value = value + gradient_read(self.acc.pop(p))
        self.acc[p] = gradient_pack(value, self.bits)

    def read(self, p, consume=False):
        return gradient_read(self.acc.pop(p) if consume else self.acc[p])


def ternary(t):
    if t.dtype != torch.float32 or t.shape[-1] % 32:
        raise ValueError("Expected FP32 groups")
    x = t.detach().reshape(-1, 32)
    scale = x.abs().amax(1, keepdim=True).clamp_min(1e-20)
    v = ((x / scale).round() + 1).byte()
    b = v[:, ::2] | (v[:, 1::2] << 2)
    return dict(data=b[:, ::2] | (b[:, 1::2] << 4), scale=scale, shape=list(t.shape))


def expand_ternary(packet):
    b = packet["data"]
    if b.ndim != 2 or b.shape[1] != 8:
        raise ValueError("Expected 32 ternary weights")
    v = torch.stack((b & 3, (b >> 2) & 3, (b >> 4) & 3, b >> 6), -1).reshape(-1, 32)
    return ((v.float() - 1) * packet["scale"]).view(packet["shape"])


class Ternary(Q4):
    def __init__(self, net, seed):
        super().__init__(net, "q4-direct", seed)
        self.mode = "q2-direct"

    @torch.no_grad()
    def encode(self, initial=False):
        for k, p in self.params.items():
            self.codes[k] = ternary(p)
            p.data = p.new_empty(0)

    @torch.no_grad()
    def expand(self):
        for k, p in self.params.items():
            p.data = expand_ternary(self.codes[k])
