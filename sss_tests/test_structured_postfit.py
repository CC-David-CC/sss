from copy import deepcopy
import unittest

from tools.residual.structured_postfit import POST, STEPS, anchors, audit, contrast, retained


class Extension(unittest.TestCase):
    def test_anchors(self):
        self.assertEqual(len(STEPS), 12)
        self.assertEqual(POST[-2:], (43008, 49152))
        for parent in audit()[:2]:
            current = deepcopy(parent)
            for r in current["rows"]:
                r["elapsed"] += 1.
            anchors(current, parent)
            for r in current["rows"]:
                r["fit"] += 1
                with self.assertRaisesRegex(ValueError, "Pilot mismatch"):
                    anchors(current, parent)
                r["fit"] -= 1

    def test_joint_count(self):
        rows = [dict(step=43008, groups=[1, 1, 1, 0]*12), dict(step=49152, groups=[0, 1, 1, 1]*12)]
        self.assertEqual(contrast(retained(rows), [1, 1, 0, 1]*12),
                         dict(both=12, continue_only=12, full_ft_only=24, neither=0,
                              continue_minus_full_ft=-12))
        rows[-1]["step"] = 43008
        with self.assertRaises(ValueError):
            retained(rows)
