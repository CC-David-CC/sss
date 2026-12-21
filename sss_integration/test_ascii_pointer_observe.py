import unittest
import torch
from sss.suites.ascii_school.pointer_steps import encoded
from .ascii_pointer_observe import collect, measure, reconcile
from .ascii_pointer_train import review
from .test_ascii_loop_scope import tiny


class Observation(unittest.TestCase):
    def test_cpu(self):
        cases = encoded("fixed", 0)[:12]
        model = tiny().eval()
        state = {k: v.clone() for k, v in model.state_dict().items()}
        for scope, t in [("full", 1), ("full", 3), ("inner", 3)]:
            data = collect(model, cases, scope, t)
            old = review(model, scope, t, t == 3, cases, None)
            reconcile(data, old)
            self.assertEqual(len(data[0]["observations"]), 6 if t == 3 else 1)
            self.assertEqual(set(r["uid"] for r in data), {uid for uid, _, _ in cases})
            self.assertAlmostEqual(
                sum(-sum(r["observations"]["1"]["logp"]) for r in data) / 24,
                old["one"]["nll"],
                places=4,
            )
            old["one"]["passed"].append("invalid")
            with self.assertRaises(ValueError):
                reconcile(data, old)
        for k, v in state.items():
            self.assertTrue(torch.equal(model.state_dict()[k], v))
        self.assertTrue(all(p.grad is None for p in model.parameters()))

    def test_counterfactual_suffix(self):
        cases = encoded("new", 1)[:6]
        changed = [
            (uid, (tokens[:-2] + b"Z" + tokens[-1:], mask), depth)
            for uid, (tokens, mask), depth in cases
        ]
        net = tiny().eval()
        left = measure(net, cases, "inner", 3, True)
        right = measure(net, changed, "inner", 3, True)
        for a, b in zip(left, right, strict=True):
            for k in ("path", "output", "top"):
                self.assertEqual(a[k], b[k])
