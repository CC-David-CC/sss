"""Test the public v2 endpoints without loading the optional training stack."""
import unittest

from tools.residual.audit_dnpa_v2 import ROOT, SEEDS, audit, plot


class V2Evidence(unittest.TestCase):
    def test_replay_and_report(self):
        records = audit(ROOT)
        self.assertEqual(plot(records), (ROOT / "learning.svg").read_text())
        for arm, expected in (("zero", [384, 384, 384]), ("bp", [383, 384, 376]),
                              ("dni", [2, 1, 7]), ("context", [1, 0, 4])):
            end = [records[s, arm, 384]["heldout"] for s in SEEDS]
            self.assertEqual([h["correct"] for h in end], expected)
            if arm == "zero":
                self.assertEqual([h["all_correct"] for h in end], [192] * 3)
            if arm in ("dni", "context"):
                self.assertTrue(all(h["geometry"]["rank"] < 4 for h in end))
