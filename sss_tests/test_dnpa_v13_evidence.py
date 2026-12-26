import unittest

from tools.residual.audit_dnpa_v13 import audit, check_budget


class QuotaEvidence(unittest.TestCase):
    def test_equal_access_and_free_decisions(self):
        groups, summary = audit()
        self.assertEqual(len(groups), 78)
        self.assertEqual((summary["calibration"]["middle"], summary["calibration"]["passed"]), (16, True))
        for a, n in (("early_exact", 218), ("early_ste", 218), ("early_reader", 53),
                     ("late_reader", 1), ("early_shift", 0), ("early_mean", 9)):
            self.assertEqual(sum(row["kept"] for row in summary["results"][a]), n)
        early = groups[6201, "early_reader"]
        self.assertEqual(early[-1]["heldout"]["opened"], [768, 0])
        with self.assertRaisesRegex(ValueError, "window"):
            check_budget("late_reader", early)
