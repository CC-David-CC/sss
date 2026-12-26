from random import Random
import unittest

import torch

from sss.suites.ascii_school.dnpa_compose import payloads
from sss.suites.ascii_school.dnpa_exposure import select
from sss.suites.ascii_school.dnpa_pairs import table
from sss.suites.ascii_school.dnpa_share import design, STEPS
from .dnpa_share import ExposureRun, encode, evaluate, gate_inputs, panel
from .dnpa_student import Student


class ExposureTests(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(314)
        self.net = Student().eval().requires_grad_(False)
        rows = []
        for i, (tag, pair, op) in enumerate(design("practice", 0)[:16]):
            t = table("practice", i)
            digits = payloads(Random(i), sorted({s for s, _, _ in t.facts}))
            rows.append(dict(facts=t.facts, start=t.start, path=t.paths[0], operation=op,
                             tags=[tag]*24, tag=tag, pair=digits[t.answer(t.paths[0])], queries=[pair],
                             values=[digits[d] for _, _, d in t.facts]))
        self.data = encode(dict(original=rows), "cpu", True)["original"]
        self.inputs = panel(dict(original=rows), "cpu")

    def test_exposure_is_only_in_practice(self):
        run = ExposureRun(self.net, 6201, "open_exact", "cpu")
        with torch.no_grad():
            run.policy.gates.fill_(-1)
        _, tag, features = gate_inputs(self.net, self.data)
        for step, training, expected in ((0, True, 32), (15, True, 32), (16, True, 0), (0, False, 0)):
            run.step = step
            gate, _ = run.decide(self.data, tag, features, training)
            self.assertEqual(int(gate.sum()), expected)
        before = run.policy.gates.detach().clone()
        self.assertEqual(run.update(self.data)["open"], 32)
        self.assertFalse(torch.equal(before, run.policy.gates))
        h = evaluate(run, self.inputs)
        self.assertEqual(h["opened"], [0, 0])
        self.assertEqual(h["swaps"]["never"], dict(both=h["both"], lost=0, rescued=0))

    def test_recent_estimate_uses_only_past_observations(self):
        run = ExposureRun(self.net, 6201, "mean", "cpu")
        first = run.update(self.data)
        self.assertEqual(first["mean"][1], 0)
        prior = float(run.policy.totals.sum()/run.policy.counts.sum())
        second = run.update(self.data)
        self.assertAlmostEqual(second["mean"][1], 32*prior**2, places=5)
        self.assertAlmostEqual(float(run.policy.counts.sum()), 32*1.8, places=5)

    def test_choose_after_exposure(self):
        curves = {k: [dict(step=t, groups=n) for t in STEPS] for k, n in (("oracle", 192), ("never", 0))}
        self.assertEqual(select(curves), (24, True))
        curves["oracle"] = curves["never"]
        self.assertEqual(select(curves), (48, False))
