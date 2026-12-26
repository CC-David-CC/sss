import unittest

from tools.residual.audit_dnpa_v5 import audit


class DemandReversal(unittest.TestCase):
    def test_retained_and_coverage(self):
        _, results = audit()
        for a, old, new in (("exact", 401, 235), ("requested", 383, 161), ("shifted", 404, 161),
                            ("uniform", 331, 345), ("adaptive", 313, 217), ("ready", 0, 0)):
            self.assertEqual(sum(r["reversed"]["group"] for r in results[a]), new)
            self.assertEqual(sum(r["original"]["group"] for r in results[a]), old)
        self.assertEqual([r["windows"][1]["field_one"] for r in results["adaptive"]], [8, 0, 0])
