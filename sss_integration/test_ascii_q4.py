import torch
import unittest
from sss_integration.ascii_q4 import Q4, pack, unpack
from sss_integration.ascii_precision import codes


class PackedTraining(unittest.TestCase):
    def test_roundtrip(self):
        x = torch.randn(64, 32)
        q, s = codes(x, 4)
        self.assertTrue(torch.equal(unpack(pack(x)), (q * s).view_as(x)))
        self.assertEqual(pack(x)["data"].numel(), x.numel() // 2)

    def test_next_step(self):
        for mode in ("q4-master", "q4-direct"):
            model = torch.nn.Linear(32, 8, bias=False)
            controller = Q4(model, mode, 42)
            opt = torch.optim.AdamW(model.parameters(), lr=0.0001)
            controller.encode(True)

            def step():
                opt.zero_grad(set_to_none=True)
                controller.expand()
                model(torch.ones(2, 32)).sum().backward()
                controller.before_step()
                opt.step()
                controller.encode()

            step()
            import copy

            saved = copy.deepcopy(controller.save())
            state = copy.deepcopy(opt.state_dict())
            self.assertEqual(bool(saved["master"]), mode == "q4-master")
            self.assertEqual(model.weight.numel(), 0)
            step()
            controller.expand()
            gold = model.weight.detach().clone()
            opt.load_state_dict(state)
            controller.restore(saved)
            step()
            controller.expand()
            self.assertTrue(torch.equal(gold, model.weight))
