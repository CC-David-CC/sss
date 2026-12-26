import unittest

import torch

from sss.suites.ascii_school.reader_commands import EXAMPLES, PRACTICE, assess, fixed, pack
from .reader_commands import features, fit, targets


class Commands(unittest.TestCase):
    def test_partition(self):
        self.assertEqual(len(set(PRACTICE)), 432)
        self.assertEqual(set(c for c, _, _ in PRACTICE), {(0, 0), (0, 1), (1, 0)})
        self.assertEqual(set(c for c, _, _ in EXAMPLES[432:]), {(1, 1)})
        for arm in ("joint", "local", "shift", "blind"):
            x = features(PRACTICE, arm)
            z = features(EXAMPLES, arm)
            self.assertEqual(tuple(x.shape), (864, 28))
            self.assertTrue(torch.equal(x, z[:864]))
            self.assertEqual(len(x.unique(dim=0)), dict(joint=864, local=576, blind=6, shift=864)[arm])
            seen = set(map(tuple, x.tolist()))
            self.assertEqual(sum(tuple(row) in seen for row in z[864:].tolist()), 288 if arm == "local" else 0)
        self.assertEqual(int((targets(0) == targets(1)).sum()), 576)
        self.assertTrue(torch.equal(targets(0).view(3, 144, 2).sum(1), targets(1).view(3, 144, 2).sum(1)))

    def test_decisions(self):
        r = assess(fixed("solver"))
        self.assertEqual(r["withheld"]["both"], 144)
        self.assertEqual(r["practice"]["both"], 432)
        for t in r["edits"]:
            self.assertEqual([v["n"] for v in t.values()], [288, 144, 144])
            self.assertTrue(all(v["wrong_change"] == 0 and v["n"] == v["both"] for v in t.values()))
        self.assertEqual(assess(fixed("always"))["withheld"]["both"], 144)
        self.assertEqual(assess(fixed("memorized"))["withheld"]["both"], 36)
        self.assertEqual(assess(fixed("inverted"))["practice"]["both"], 0)
        with self.assertRaises(ValueError):
            pack(fixed("never")[:-1])

    def test_replay_and_blind(self):
        a = fit(35, "blind")
        b = fit(35, "blind")
        self.assertEqual(a["private_table"], b["private_table"])
        for u, v in zip(a["rows"], b["rows"], strict=True):
            self.assertEqual(u["model"], v["model"])
            self.assertEqual(u["withheld"]["both"], 36)
