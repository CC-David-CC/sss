import unittest

import torch

from sss_integration.ascii_school_cuda import Small

from .delayed_memory import chunk, execute


class Memory(unittest.TestCase):
    def test_reset(self):
        torch.manual_seed(11)
        torch.set_num_threads(1)
        net = Small(2, 32, 64, 1, 1, 4, 2).eval().requires_grad_(False)
        a = net.embed(torch.randint(128, (1, 83)))
        for mode in ("full", "local", "hidden", "separate", "reinject"):
            ref, _ = execute(net, a, mode, 83)
            execute(net, a.flip(1), mode, 8)
            y, size = execute(net, a, mode, 7)
            torch.testing.assert_close(ref, y, atol=1e-5, rtol=1e-5)
            self.assertEqual(
                size,
                2
                * 2
                * 16
                * 4
                * (64 if mode == "local" else 83)
                * (1 if mode in ("full", "local") else 2),
            )
        _, cache = chunk(net, a, 0, [None] * 2, 0)
        with self.assertRaisesRegex(ValueError, "reset"):
            chunk(net, a, 0, cache, 0)
