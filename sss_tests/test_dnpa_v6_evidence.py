import unittest

from sss.suites.ascii_school.dnpa_binding import schedule
from sss.suites.ascii_school.dnpa_binding_report import check_allocation
from tools.residual.audit_dnpa_v6 import audit


class BindingEvidence(unittest.TestCase):
    def test_invalid_shuffle(self):
        entry = schedule(6201, "balanced")[0]
        with self.assertRaises(ValueError):
            check_allocation(entry, dict(fields=[1]*16, use=[1]*16, lead=.01), "shuffle")

    def test_matched_results(self):
        rows, results = audit()
        for b, ex, semantic in (("balanced", 242, 124), ("skew", 68, 21)):
            for a, n in (("exact", ex), ("semantic", semantic), ("shuffle", 0), ("query", 0)):
                self.assertEqual(sum(x["groups"] for x in results[b][a]), n)
        self.assertEqual(len(rows), 216)
