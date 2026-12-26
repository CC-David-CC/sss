from copy import deepcopy
import unittest

from sss.suites.ascii_school.dnpa_compose import STEPS, select
from sss.suites.ascii_school.dnpa_compose_report import check_masks
from tools.residual.audit_dnpa_v9 import audit, check_score


class MembershipEvidence(unittest.TestCase):
    def test_threshold_and_support(self):
        curves = {arm: [dict(step=t, groups=n) for t in STEPS] for arm, n in
                  (("expected", 48), ("fixed", 29))}
        self.assertEqual(select(curves), (16, False))
        curves["fixed"][4]["groups"] = 28
        self.assertEqual(select(curves), (16, True))
        panel = dict(both_mask=[1]*192, mask=[1]*192, both=192, groups=192, overlap=[[48, 48]]*4)
        with self.assertRaisesRegex(ValueError, "overlap"):
            check_masks(deepcopy(panel), True)
        check_masks(panel, False)
        self.assertEqual(panel["overlap"], [[48, 48, 48]]*4)

    def test_endpoints_and_controls(self):
        groups, summary = audit()
        self.assertEqual(len(groups), 24)
        self.assertFalse(summary["calibration"]["passed"])
        for arm, base, transfer in (("ste", 446, 129), ("soft", 515, 359), ("expected", 57, 21)):
            for key, value in (("base", base), ("transfer", transfer)):
                self.assertEqual(sum(rows[-1]["heldout"][key]["groups"] for (_, a), rows
                                     in groups.items() if a == arm), value)
        h = deepcopy(groups[6201, "soft"][-1]["heldout"]["base"])
        h["edits"]["request"]["flips"][1] = 192
        with self.assertRaisesRegex(ValueError, "intervention"):
            check_score(h, "soft", "base")
