import unittest

from tools.residual.audit_dnpa_v10 import audit, check_sibling


class InterferenceEvidence(unittest.TestCase):
    def test_support_and_invariance(self):
        groups, summary = audit()
        self.assertEqual((summary["calibration"]["middle"], summary["calibration"]["passed"]), (32, True))
        self.assertEqual(len(groups), 24)
        for a, expected in (("ste", 36), ("soft", 87), ("masked_ste", 576), ("masked_soft", 576),
                            ("shift_ste", 228), ("shift_soft", 207)):
            self.assertEqual(sum(r["transfer"]["groups"]["kept"] for r in summary["results"][a]), expected)
        h = groups[6202, "masked_soft"][-1]["heldout"]["transfer"]
        h["edits"]["request"]["route_flips"][1] += 1
        with self.assertRaisesRegex(ValueError, "sibling"):
            check_sibling(h)
