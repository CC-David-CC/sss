import unittest
from tools.residual.audit_dnpa_v7 import audit


class ForecastEvidence(unittest.TestCase):
    def test_feedback_delay(self):
        rows, results = audit()
        self.assertEqual(len(rows), 360)
        for b, n, m, k in (("balanced", 190, 143, 9), ("skew", 52, 120, 11)):
            self.assertEqual(sum(r["groups"] for r in results[b]["learned"]), n)
            self.assertEqual(sum(r["groups"] for r in results[b]["lag8"]), m)
            self.assertEqual([r["feedback"]["wait"] for r in results[b]["wait"]], [k]*3)
            self.assertEqual(sum(r["groups"] for r in results[b]["shuffle"]), 0)
