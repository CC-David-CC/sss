import unittest

import torch

from .ascii_packed import Binary
from .ascii_resident_binary import ResidentBinary


class ResidentTest(unittest.TestCase):
    def test_split(self):
        gen = torch.Generator().manual_seed(4201)

        def make(cls):
            return cls(torch.nn.Linear(64, 7, bias=False), 4201)

        a, b = make(Binary), make(ResidentBinary)
        for i in range(12):
            update = torch.randn(7, 64, generator=gen)
            update[0] = 0
            update[1, 0] = -0.0
            for codec in (a, b):
                p = codec.params["weight"]
                with torch.no_grad():
                    if not i:
                        p.zero_()
                    p.add_(update)
                    p[0, 0] = -0.0
                    p[1, 1] = -0.0
                codec.encode()
                codec.expand()
            self.assertTrue(torch.equal(a.params["weight"], b.params["weight"]))
            for key in ("scale", "data"):
                self.assertTrue(
                    torch.equal(
                        a.save()["codes"]["weight"][key],
                        b.save()["codes"]["weight"][key],
                    )
                )
            if i == 4:
                fresh = make(ResidentBinary)
                fresh.restore(a.save())
                a.restore(b.save())
                b = fresh
        with torch.no_grad():
            b.params["weight"][0, 0] = 2
        with self.assertRaises(ValueError):
            b.save()
