import unittest

from tools.residual.audit_dnpa_v11 import audit, score


class ConditionalSharing(unittest.TestCase):
    def test_roles_and_trajectory(self):
        groups, summary = audit()
        pilot = summary["calibration"]
        self.assertEqual((pilot["middle"], pilot["passed"]), (16, True))
        self.assertEqual(len(groups), 27)
        for arm, expected in (("always", 437), ("never", 0), ("oracle", 576), ("shuffle", 81),
                              ("ste", 202), ("exact", 102), ("reader", 58), ("shift", 0)):
            self.assertEqual(sum(x["kept"] for x in summary["results"][arm]), expected)
        h = groups[6202, "oracle"][-1]["heldout"]
        self.assertEqual(h["opened"], [768, 0])
        for edit in ("low0", "low1"):
            e = h["edits"][edit]
            self.assertEqual((e["relevant"]["both"], e["nuisance"]["both"]), (384, 384))
        h["edits"]["low1"]["relevant"]["both"] -= 1
        with self.assertRaisesRegex(ValueError, "sibling"):
            score(h, "oracle")
