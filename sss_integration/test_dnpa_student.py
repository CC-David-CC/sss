import unittest

import torch
from torch.nn import functional as F

from sss.suites.ascii_school.dnpa_pairs import contrasts, panels, table
from .dnpa_student import Predictors, Student, batch, observe


class PacketTest(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(91)
        self.data = batch([table("practice", i) for i in range(6)], "cpu")

    def test_exact_vjp_and_predictor_isolation(self):
        data = self.data
        for mode in ("fixed", "ste"):
            net, predictor = Student(), Predictors()
            packet, loss, parts, weights, routes = observe(net, data, mode, True)
            self.assertTrue(bool((parts.norm(dim=(-1, -2)) > 0).all()))
            if mode == "fixed":
                mask = data["truth"] >= 0
                self.assertTrue(torch.equal(routes.argmax(-1)[mask], data["truth"][mask]))
            pred = predictor(packet, weights)
            predictor.fit(pred, parts).backward()
            self.assertIsNone(net.digit.weight.grad)
            packet.backward(parts.mean(1) / len(packet))
            split = {k: p.grad.clone() for k, p in net.named_parameters() if p.grad is not None}
            net.zero_grad(set_to_none=True)
            packet = net.produce(data["facts"])
            _, w = net.route(data["facts"], data["start"], data["paths"], mode)
            logits = net.teacher(w @ packet, data["answer"])
            ref = F.cross_entropy(logits.flatten(0, -2), data["answer"].flatten())
            ref.backward()
            torch.testing.assert_close(ref, loss)
            for k, p in net.named_parameters():
                if p.grad is not None:
                    torch.testing.assert_close(p.grad, split[k], atol=1e-7, rtol=1e-4)

    def test_eval_is_read_only(self):
        model = Student().eval()
        observe(model, self.data, "fixed", False)
        self.assertTrue(all(p.grad is None for p in model.parameters()))

    def test_paired_oracle(self):
        groups = panels(24, 24, 24)
        seen = set()
        for split, items in groups.items():
            for i, item in enumerate(items):
                self.assertNotIn(item.topology(), seen)
                seen.add(item.topology())
                if split == "practice":
                    continue
                pairs = contrasts(item, i)
                self.assertEqual(len(pairs), 7)
                self.assertEqual(item.topology(), pairs["ids"][0].topology())
                for key, (changed, inv) in pairs.items():
                    self.assertEqual(len(changed.facts), 24)
                    self.assertEqual(sorted(s for s, _, _ in changed.facts),
                                     sorted(d for _, _, d in changed.facts))
                    answer = changed.answer(changed.paths[0])
                    self.assertEqual((inv[answer] if inv else answer) != item.answer(item.paths[0]),
                                     key in ("relation", "key", "needed"))
