import unittest
import torch

from sss.suites.ascii_school.dnpa_fields import ARMS, plan, payloads, record
from sss.suites.ascii_school.dnpa_pairs import table
from .dnpa_field_train import Run, choose, encode, forecast
from .dnpa_student import Student


class DistinctFields(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(21)
        self.net = Student().eval().requires_grad_(False)
        rows = [table("practice", i) for i in range(32)]
        self.data = encode([record(t, payloads(t, "practice", i)) for i, t in enumerate(rows)], "cpu")

    def test_no_early_label_access(self):
        changed = dict(self.data, answer=self.data["answer"].clone())
        changed["answer"][:, 1:] = changed["answer"][:, 1:].roll(1, 0)
        for arm in ARMS:
            a, b = [Run(self.net, 6201, arm, "cpu") for _ in range(2)]
            entry = plan(6201)[0]
            trace = a.update(self.data, entry)
            b.update(changed, entry)
            self.assertEqual(len(set(trace["rows"])), 16)
            self.assertEqual(all(torch.equal(x, y) for x, y in
                                 zip(a.model.parameters(), b.model.parameters(), strict=True)), arm != "exact")

    def test_adaptive_and_equivalent_latents(self):
        e = plan(6201)[0]
        request = torch.tensor(e["request"])
        rows, classes = choose("adaptive", request, torch.tensor(e["uniform"]), torch.tensor([0., 1.]))
        self.assertEqual(len(set(rows.tolist())), 16)
        self.assertEqual(int((classes == 2).sum()), 8)
        packet = torch.randn(32, 3, 2, 128)
        values = self.data["values"][:, 0]
        delta = torch.randn_like(packet[:, :, 0])
        equivalent = packet + torch.stack((delta, -delta), 2)
        a, b = [forecast(self.net, x, values, rows, classes) for x in (packet, equivalent)]
        torch.testing.assert_close(a, b)
        self.assertEqual(int(a[:, 0].count_nonzero()), 0)
        self.assertEqual(int((a.abs().sum((2, 3)) > 0).sum()), 16)
