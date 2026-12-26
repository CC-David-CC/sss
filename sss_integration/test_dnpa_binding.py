import unittest

import torch

from sss.suites.ascii_school.dnpa_binding import ARMS, BUDGETS, SEEDS, schedule
from sss.suites.ascii_school.dnpa_pairs import table
from sss.suites.ascii_school.dnpa_fields import record, payloads
from .dnpa_binding import Run, tensors, select
from .dnpa_student import Student


class BindingTest(unittest.TestCase):
    def test_matching(self):
        for s in SEEDS:
            for budget in BUDGETS:
                for i, e in enumerate(schedule(s, budget)):
                    fields = [q ^ ((j//6) % 2) for q, j in zip(e["query"], e["order"])][:16]
                    self.assertEqual(sum(fields), 8 if budget == "balanced" else (4 if i < 24 else 12))
                    self.assertEqual(sum(e["query"][:16]), 8)
                    self.assertEqual(sorted(e["permutation"]), list(range(16)))

    def test_label_isolation(self):
        torch.manual_seed(12)
        net = Student().eval().requires_grad_(False)
        entry = schedule(6201, "balanced")[0]
        rows = []
        for i in entry["order"]:
            t = table("practice", i)
            r = record(t, payloads(t, "practice", i))
            tag = i//6 % 2
            rows.append(dict(r, tags=[tag]*24, oracle_tag=tag))
        data = tensors(rows, "cpu")
        other = dict(data, answer=data["answer"].clone())
        other["answer"][:, 1:] = data["answer"][:, 1:].flip(1)
        for arm in ARMS:
            x, y = [Run(net, 6201, arm, "cpu") for _ in range(2)]
            event = x.update(data, entry)
            y.update(other, entry)
            self.assertEqual(sorted(event["fields"]), sorted(event["use"]))
            self.assertEqual(all(torch.equal(a,b) for a,b in zip(x.model.parameters(), y.model.parameters())),
                             arm not in ("exact", "query"))

    def test_freeze_rule(self):
        curves = {arm: [dict(step=t, validation=dict(groups=n)) for t in (16,24,32)]
                  for arm, n in (("exact", 48), ("query", 29), ("uniform", 25))}
        self.assertEqual(select(curves), (24, False))
        curves["exact"][2]["validation"]["groups"] = 49
        self.assertEqual(select(curves), (32, True))
