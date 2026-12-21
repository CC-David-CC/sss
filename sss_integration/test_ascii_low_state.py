import unittest
import torch
from sss_integration.ascii_low_state import LowState


class Replay(unittest.TestCase):
    def test_modes(self):
        for g, m in [(False, False), (True, False), (False, True), (True, True)]:
            net = torch.nn.Linear(8, 16)
            opt = torch.optim.AdamW(net.parameters(), lr=0.001)
            x = torch.ones(4, 8)
            net(x).sum().backward()
            opt.step()
            opt.zero_grad(set_to_none=True)
            state = LowState(opt, g, m)
            for _ in range(2):
                net(x).sum().backward()
            for p in net.parameters():
                self.assertIsNone(p.grad)
                self.assertEqual(
                    state.acc[p].dtype, torch.bfloat16 if g else torch.float32
                )
                self.assertTrue(torch.all(state.acc[p] == 8))
            state.step()
            for p in net.parameters():
                self.assertEqual(opt.state[p]["step"].item(), 2)
                self.assertEqual(
                    opt.state[p]["exp_avg_sq"].dtype,
                    torch.bfloat16 if m else torch.float32,
                )
            self.assertFalse(state.acc)
            with self.assertRaises(ValueError):
                state.step()
            state.close()

    def test_fresh(self):
        net = torch.nn.Linear(8, 16)
        opt = torch.optim.AdamW(net.parameters(), lr=0.001)
        state = LowState(opt, True, True, fresh=True)
        net(torch.ones(4, 8)).sum().backward()
        state.step()
        state.close()
        for p in net.parameters():
            self.assertEqual(opt.state[p]["step"].item(), 1)
            self.assertEqual(opt.state[p]["exp_avg"].dtype, torch.bfloat16)
        with self.assertRaises(ValueError):
            LowState(opt, fresh=True)

    def test_wide(self):
        from .ascii_low_state import WideSums

        model = torch.nn.Linear(1, 1, bias=False)
        sums = WideSums(model)
        for value in (2**25, 1, -(2**25)):
            model.weight.grad = torch.full_like(model.weight, value)
            sums.collect()
        sums.finish()
        self.assertEqual(model.weight.grad.item(), 1)
        self.assertFalse(sums.acc)
