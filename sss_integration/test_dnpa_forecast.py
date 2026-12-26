import unittest

import torch

from sss.suites.ascii_school.dnpa_binding import schedule
from sss.suites.ascii_school.dnpa_fields import record, payloads
from sss.suites.ascii_school.dnpa_pairs import table
from .dnpa_binding import tensors
from .dnpa_forecast import ForecastRun
from .dnpa_student import Student


class ForecastTests(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(21)
        self.net = Student().eval().requires_grad_(False)
        self.entry = schedule(6201, "balanced")[0]
        rows = []
        for i in self.entry["order"]:
            t = table("practice", i)
            tag = i//6 % 2
            rows.append(dict(record(t, payloads(t, "practice", i)), tags=[tag]*24, oracle_tag=tag))
        self.data = tensors(rows, "cpu")

    def run_arm(self, arm):
        return ForecastRun(self.net, 6201, arm, "cpu")

    def test_first_eight_steps_are_independent_of_pending_answer(self):
        a, b = self.run_arm("lag8"), self.run_arm("lag8")
        changed = dict(self.data, answer=self.data["answer"].clone())
        changed["answer"][:, 1:] = changed["answer"][:, 1:].flip(1)
        for _ in range(8):
            e = a.update(self.data, self.entry)
            b.update(changed, self.entry)
            self.assertEqual(e["settled"], 0)
            self.assertEqual(e["prediction"], [.5]*16)
            self.assertTrue(all(torch.equal(x,y) for x,y in zip(a.model.parameters(), b.model.parameters())))
        self.assertEqual(a.update(self.data, self.entry)["settled"], 1)
        self.assertEqual(int(a.counts.sum()), 8+16)

    def test_uncertainty_policy_and_synchronized_reference(self):
        for arm, control in (("wait", "exact"), ("abstain", "ready")):
            run, ref = self.run_arm(arm), self.run_arm(control)
            event = run.update(self.data, self.entry)
            ref.update(self.data, self.entry)
            self.assertEqual(event["decision"], "wait" if arm == "wait" else "zero")
            self.assertTrue(all(torch.equal(x,y) for x,y in zip(run.model.parameters(), ref.model.parameters())))
            run.counts[:, 0] = 1000
            self.assertEqual(run.update(self.data, self.entry)["decision"], "forecast")

    def test_shuffling_preserves_confidence_histogram(self):
        left, right = self.run_arm("learned"), self.run_arm("shuffle")
        for run in (left, right):
            run.counts[:, 1] = torch.arange(1,5)
        x, y = [run.update(self.data, self.entry)["prediction"] for run in (left, right)]
        self.assertNotEqual(x, y)
        self.assertEqual(sorted(x), sorted(y))
