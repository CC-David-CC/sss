import unittest

import torch

from .ascii_packed import ThreeBit
from .ascii_q3_carry import CarryThree


class CarryCheck(unittest.TestCase):
    def test_restart(self):
        gen = torch.Generator().manual_seed(83)

        def make(cls=CarryThree):
            return cls(torch.nn.Linear(64, 8, bias=False), 71)

        a, b = make(), make(ThreeBit)
        initial = torch.randn(8, 64, generator=gen)
        for codec in (a, b):
            codec.params["weight"].data.copy_(initial)
            codec.encode(True)
            codec.expand()
        self.assertEqual(a.errors["weight"].count_nonzero(), 0)
        self.assertTrue(torch.equal(a.params["weight"], b.params["weight"]))
        with self.assertRaises(ValueError):
            a.encode(True)
        for i in range(8):
            d = torch.randn(8, 64, generator=gen) * 0.01
            target = (a.params["weight"].detach() + d) + a.errors["weight"]
            for codec in (a, b):
                codec.params["weight"].data.add_(d)
                codec.encode()
                codec.expand()
            torch.testing.assert_close(
                a.params["weight"] + a.errors["weight"], target, rtol=1e-6, atol=1e-6
            )
            self.assertTrue(torch.equal(a.params["weight"], b.params["weight"]))
            if i == 0:
                saved = a.save()
                b = make()
                b.restore(saved)
                for k in ("carry_steps", "carry_v1"):
                    with self.assertRaises(ValueError):
                        make().restore({j: v for j, v in saved.items() if j != k})
                with self.assertRaises(ValueError):
                    make().restore(
                        dict(
                            saved, carry_v1={"weight": torch.full_like(d, float("nan"))}
                        )
                    )
        self.assertEqual(b.updates, 8)

    def test_round_restore(self):
        from types import SimpleNamespace

        from tools.residual.q3_followup import Recording

        from .ascii_ternary_screen import Screen

        net = torch.nn.Linear(64, 8, bias=False)
        args = SimpleNamespace(
            seed=4201, arm="ladder", feedback="fp32", q2_rule="nearest-refit"
        )
        owner = SimpleNamespace(h=SimpleNamespace(net=net), args=args)
        q2 = Screen(net, 4201, args.q2_rule)
        q2.encode(True)
        q2.expand()
        codec = Recording(owner)
        codec.restore(q2.save(), step=272 * 64)
        codec.switch(3)
        for _ in range(64):
            net.weight.data.add_(0.0001)
            codec.encode()
            codec.expand()
        packet = codec.save()
        check = Recording(owner)
        check.restore(packet, step=273 * 64)
        self.assertEqual(check.current.updates, 64)
        with self.assertRaises(ValueError):
            check.restore(packet, step=274 * 64)
        args.feedback = "off"
        with self.assertRaises(ValueError):
            Recording(owner).restore(packet, step=273 * 64)
