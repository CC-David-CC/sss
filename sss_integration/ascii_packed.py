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


def three_bit(t, gen=None):
    """Pack four pairs of two-bit codes per eight weights plus one high plane."""
    if t.dtype != torch.float32 or t.shape[-1] % 32:
        raise ValueError("Expected FP32 groups of 32")
    x = t.detach().reshape(-1, 32)
    scale = x.abs().amax(1, keepdim=True).clamp_min(1e-20) / 3
    z = (x / scale).clamp(-3, 3)
    if gen is None:
        z = z.round()
    else:
        lo = z.floor()
        z = lo + (torch.rand(z.shape, device=z.device, generator=gen) < z - lo)
    u = (z + 3).byte()
    low = u & 3
    low = low[:, ::2] | (low[:, 1::2] << 2)
    low = low[:, ::2] | (low[:, 1::2] << 4)
    high = u >> 2
    for shift in (1, 2, 4):
        high = high[:, ::2] | (high[:, 1::2] << shift)
    return dict(data=torch.cat((low, high), 1), scale=scale, shape=list(t.shape))


def expand_three_bit(packet):
    data = packet["data"]
    if data.dtype != torch.uint8 or data.ndim != 2 or data.shape[1] != 12:
        raise ValueError("Expected 12 bytes per Q3 group")
    low, high = data[:, :8], data[:, 8:]
    for shift in (4, 2, 1):
        if shift > 1:
            low = torch.stack((low & ((1 << shift) - 1), low >> shift), -1).reshape(
                len(data), -1
            )
        high = torch.stack((high & ((1 << shift) - 1), high >> shift), -1).reshape(
            len(data), -1
        )
    return (((low | (high << 2)).float() - 3) * packet["scale"]).view(packet["shape"])


class ThreeBit(Q4):
    def __init__(self, net, seed):
        super().__init__(net, "q4-direct", seed)
        self.mode = "q3-direct"

    @torch.no_grad()
    def encode(self, initial=False):
        for key, p in self.params.items():
            self.codes[key] = three_bit(p, None if initial else self.gen)
            p.data = p.new_empty(0)

    @torch.no_grad()
    def expand(self):
        for key, p in self.params.items():
            p.data = expand_three_bit(self.codes[key])


def high_bit(t, bits, gen=None):
    """Q5 through Q8. Two low nibbles per byte and optional bit planes."""
    if t.dtype != torch.float32 or t.shape[-1] % 32 or bits not in (5, 6, 7, 8):
        raise ValueError("Expected FP32 groups of 32 and Q5-Q8")
    x = t.detach().reshape(-1, 32)
    bound = (1 << (bits - 1)) - 1
    scale = x.abs().amax(1, keepdim=True).clamp_min(1e-20) / bound
    z = (x / scale).clamp(-bound, bound)
    if gen is None:
        z = z.round()
    else:
        lo = z.floor()
        z = lo + (torch.rand(z.shape, device=z.device, generator=gen) < z - lo)
    u = (z + bound).byte()
    if bits < 8:
        low = (u[:, ::2] & 15) | (u[:, 1::2] << 4)
        planes = [low]
        for b in range(4, bits):
            v = (u >> b) & 1
            for shift in (1, 2, 4):
                v = v[:, ::2] | (v[:, 1::2] << shift)
            planes.append(v)
        u = torch.cat(planes, dim=1)
    return dict(data=u, scale=scale, shape=list(t.shape))


def expand_high_bit(packet, bits):
    data = packet["data"]
    if (
        bits not in (5, 6, 7, 8)
        or data.dtype != torch.uint8
        or data.ndim != 2
        or data.shape[1] != bits * 4
    ):
        raise ValueError("Wrong packed Q5-Q8 group")
    u = data
    if bits < 8:
        low = data[:, :16]
        u = torch.stack((low & 15, low >> 4), -1).reshape(-1, 32)
        for b in range(4, bits):
            v = data[:, b * 4 : b * 4 + 4]
            for shift in (4, 2, 1):
                v = torch.stack((v & ((1 << shift) - 1), v >> shift), -1).reshape(
                    len(data), -1
                )
            u = u | (v << b)
    return ((u.float() - ((1 << (bits - 1)) - 1)) * packet["scale"]).view(
        packet["shape"]
    )


class HighBit(Q4):
    def __init__(self, net, seed, bits):
        if bits not in (5, 6, 7, 8):
            raise ValueError("Expected Q5-Q8")
        super().__init__(net, "q4-direct", seed)
        self.bits = bits
        self.mode = f"q{bits}-direct"

    @torch.no_grad()
    def encode(self, initial=False):
        for key, p in self.params.items():
            self.codes[key] = high_bit(p, self.bits, None if initial else self.gen)
            p.data = p.new_empty(0)

    @torch.no_grad()
    def expand(self):
        for key, p in self.params.items():
            p.data = expand_high_bit(self.codes[key], self.bits)
