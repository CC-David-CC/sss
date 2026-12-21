import torch
import unittest
from .ascii_packed import (
    Binary,
    PackedSums,
    binary,
    expand_binary,
    gradient_pack,
    gradient_read,
)


class Packed(unittest.TestCase):
    def test_signed(self):
        x = torch.arange(-32, 32, dtype=torch.float32).reshape(2, 32)
        item = binary(x)
        self.assertEqual(item["data"].numel(), 8)
        self.assertTrue(
            torch.equal(
                expand_binary(item),
                torch.where(x >= 0, 1, -1) * x.abs().mean(1, keepdim=True),
            )
        )
        model = torch.nn.Linear(32, 8, bias=False)
        q = Binary(model, 13)
        q.encode(True)
        before = q.save()
        q.restore(before)
        self.assertTrue(
            torch.equal(model.weight, expand_binary(before["codes"]["weight"]))
        )

    def test_sums(self):
        for bits in (4, 8):
            x = torch.linspace(-1, 1, 64).view(2, 32)
            packet = gradient_pack(x, bits)
            self.assertEqual(packet["data"].numel(), 8 * bits)
            self.assertLessEqual(
                (gradient_read(packet) - x).abs().max().item(),
                0.501 / ((1 << (bits - 1)) - 1),
            )
            model = torch.nn.Linear(32, 32)
            opt = torch.optim.AdamW(model.parameters())
            state = PackedSums(opt, bits, fresh=True)
            for _ in range(3):
                model(torch.ones(1, 32)).sum().backward()
            for p in model.parameters():
                self.assertTrue(torch.allclose(state.read(p), torch.full_like(p, 3.0)))
            state.step()
            self.assertFalse(state.acc)
            state.close()

    def test_widths(self):
        from .ascii_widths import convert
        from .ascii_precision import codes

        x = torch.linspace(-1, 1, 256).reshape(4, 64)
        x[0] = 0
        for bits in range(1, 9):
            y, n = convert(x, bits)
            self.assertEqual(n, 32 * (bits + 1))
            if bits > 1:
                q, s = codes(x, bits)
                self.assertTrue(torch.equal(y, (q * s).view_as(x)))
            self.assertTrue(torch.isfinite(y).all())
        for bits in (0, 9, False):
            with self.assertRaises(ValueError):
                convert(x, bits)

    def test_ternary(self):
        from .ascii_packed import Ternary, ternary, expand_ternary
        from .ascii_widths import convert

        x = torch.randn(8, 32)
        x[0] = 0
        q = ternary(x)
        self.assertEqual(q["data"].numel(), 64)
        self.assertTrue(torch.equal(expand_ternary(q), convert(x, 2)[0]))
        model = torch.nn.Linear(32, 8, bias=False)
        state = Ternary(model, 42)
        state.encode()
        saved = state.save()
        self.assertEqual(saved["master"], {})
        state.restore(saved)
        self.assertTrue(
            torch.equal(model.weight, expand_ternary(saved["codes"]["weight"]))
        )

    def test_three_bit(self):
        from .ascii_packed import ThreeBit, three_bit, expand_three_bit
        from .ascii_widths import convert

        x = torch.randn(4, 8, 64)
        x[0] = 0
        x[1] = torch.arange(64) % 7 - 3
        packet = three_bit(x)
        self.assertEqual(packet["data"].numel() * 8, 3 * x.numel())
        self.assertEqual(packet["scale"].numel() * 32, x.numel())
        self.assertTrue(torch.equal(expand_three_bit(packet), convert(x, 3)[0]))
        with self.assertRaises(ValueError):
            three_bit(x[..., :31])
        model = torch.nn.Linear(64, 32, bias=False)
        state = ThreeBit(model, 11)
        state.encode(True)
        from copy import deepcopy

        saved = deepcopy(state.save())
        self.assertFalse(saved["master"])
        state.expand()
        model.weight.data.add_(0.002)
        state.encode()
        expected = state.codes["weight"]["data"].clone()
        state.restore(saved)
        model.weight.data.add_(0.002)
        state.encode()
        self.assertTrue(torch.equal(expected, state.codes["weight"]["data"]))

    def test_high_bit(self):
        from copy import deepcopy
        from .ascii_packed import HighBit, high_bit, expand_high_bit
        from .ascii_widths import convert

        for bits in range(5, 9):
            x = torch.randn(2, 32, 128)
            x[0, 0] = 0
            x[0, 1, :32] = torch.linspace(-3, 3, 32)
            packet = high_bit(x, bits)
            self.assertEqual(packet["data"].numel() * 8, bits * x.numel())
            self.assertTrue(
                torch.equal(expand_high_bit(packet, bits), convert(x, bits)[0])
            )
            model = torch.nn.Linear(64, 32, bias=False)
            codec = HighBit(model, 42, bits)
            codec.encode(True)
            saved = deepcopy(codec.save())
            self.assertFalse(saved["master"])
            codec.expand()
            model.weight.data.add_(0.0005)
            codec.encode()
            expected = codec.codes["weight"]["data"].clone()
            codec.restore(saved)
            model.weight.data.add_(0.0005)
            codec.encode()
            self.assertTrue(torch.equal(expected, codec.codes["weight"]["data"]))
            with self.assertRaises(ValueError):
                expand_high_bit(packet, 5 if bits == 8 else bits + 1)
