import unittest

from tools.residual.audit_dnpa_v3 import ROOT, SEEDS, audit, check_counts, plot


class RoutingEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = audit()

    def test_free_vs_forced(self):
        for seed in SEEDS:
            for name, shuffled in (("long", 45), ("heldout", 39)):
                for arm in ("router", "decoder", "producer", "joint"):
                    h = self.data[seed, arm, 384][name]
                    self.assertEqual((h["correct"], h["routes"], h["checks"]["shuffled_routes"]),
                                     (384, 384, shuffled))
                h = self.data[seed, "router_ce0", 384][name]
                self.assertEqual(h["controls"]["forced"], 384)
                self.assertLess(h["correct"], 65)
                with self.assertRaises(ValueError):
                    check_counts(dict(h, routes=385), name, True)

    def test_joint_and_token(self):
        for a, k, expected in (("joint_ce0", "long", [185, 158, 191]),
                               ("joint", "long", [192]*3), ("token", "heldout", [0]*3)):
            self.assertEqual([self.data[s, a, 384][k]["all_correct"] for s in SEEDS], expected)
        self.assertEqual(plot(self.data), (ROOT / "learning.svg").read_text())
