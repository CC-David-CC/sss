import unittest

from tools.residual.audit_dnpa_v12 import audit, swaps


class ExposureEvidence(unittest.TestCase):
    def test_free_gates_and_interventions(self):
        groups, summary = audit()
        self.assertEqual((summary["calibration"]["middle"], summary["calibration"]["passed"]), (24, True))
        self.assertEqual(len(groups), 45)
        for arm, n in (("ste", 224), ("exact", 224), ("reader", 224), ("open_ste", 576),
                       ("open_exact", 576), ("open_reader", 434), ("open_mean", 384), ("open_shift", 0)):
            self.assertEqual(sum(x["kept"] for x in summary["results"][arm]), n)
        for arm in ("open_ste", "open_exact", "open_reader"):
            for s in (6201, 6202, 6203):
                h = groups[s, arm][-1]["heldout"]
                self.assertEqual((h["groups"], h["opened"]), (192, [768, 0]))
        h["swaps"]["always"]["rescued"] += 1
        with self.assertRaisesRegex(ValueError, "intervention"):
            swaps(h, "open_reader")
