from collections import Counter
from random import Random
import unittest

import torch

from sss.suites.ascii_school.dnpa_compose import payloads
from sss.suites.ascii_school.dnpa_pairs import table
from sss.suites.ascii_school.dnpa_share import ARMS, design, masks, MODES
from .dnpa_share import Run, encode, evaluate, panel, permute
from .dnpa_student import Student


class ShareTests(unittest.TestCase):
    def test_support_and_flips(self):
        items = design("practice", 0)
        for h in range(3):
            block = items[h::3]
            self.assertEqual(len({q for _, q, _ in block}), 64)
            counts = Counter((tag, q[0] % 2, q[1] % 2, op) for tag, q, op in block)
            self.assertEqual((len(counts), set(counts.values())), (32, {2}))
            for tag, q, op in block:
                for j in (0, 1):
                    edit = list(q)
                    edit[j] ^= 1
                    before, after = masks(q, tag, op), masks(edit, tag, op)
                    for reader in (0, 1):
                        self.assertEqual(before[reader] != after[reader], (reader ^ tag ^ op[reader]) == j)

    def test_balanced_permutation(self):
        x = torch.tensor(list(MODES.values())).repeat_interleave(192, 0)
        y = permute(x, False)
        self.assertEqual((y == x).sum(0).tolist(), [384, 384])
        self.assertTrue(torch.equal(y.view(4, 192, 2).sum(0), x.view(4, 192, 2).sum(0)))

    def test_credit_timing_and_causal_panels(self):
        torch.manual_seed(313)
        net = Student().eval().requires_grad_(False)
        rows = []
        for i, (tag, pair, op) in enumerate(design("practice", 0)[:16]):
            t = table("practice", i)
            digits = payloads(Random(i), sorted({s for s, _, _ in t.facts}))
            rows.append(dict(facts=t.facts, start=t.start, path=t.paths[0], operation=op,
                             tags=[tag]*24, tag=tag, pair=digits[t.answer(t.paths[0])], queries=[pair],
                             values=[digits[d] for _, _, d in t.facts]))
        data = encode(dict(original=rows), "cpu", True)["original"]
        probes = panel(dict(original=rows), "cpu")
        for arm in ARMS:
            run = Run(net, 6201, arm, "cpu")
            e = run.update(data)
            self.assertEqual(e["reader"][1], 0)
            self.assertEqual(int(run.policy.counts.sum()), 32)
            if arm in ("zero", "always", "never", "oracle", "shuffle"):
                self.assertTrue(torch.equal(run.policy.gates, torch.full_like(run.policy.gates, .1)))
            result = evaluate(run, probes)
            if arm in ("oracle", "never"):
                self.assertEqual(result["edits"]["low1"]["nuisance"]["flips"], 0)
            if arm == "oracle":
                self.assertEqual(result["opened"], [64, 0])
            if arm == "never":
                self.assertEqual(result["edits"]["low0"]["relevant"]["state"], 0)
