import unittest

from tools.residual.audit_structured_locator import audit, verify, verify_stage


class LocatorReplay(unittest.TestCase):
    def test_row_overlap_and_endpoint_anchors(self):
        runs = audit()
        self.assertEqual(sum(len(r["rows"]) for r in runs), 32)
        for r in runs:
            endpoint = r["rows"][-1]
            native = endpoint["stages"][-1]
            self.assertEqual(native["free"]["groups"], 0)
            self.assertEqual(native["locations"]["oracle"]["direct"]["groups"], 48)
            self.assertEqual(native["locations"]["wrong"]["rows"], 0)
            self.assertTrue(all(x["scores"]["groups"] == 0 for x in endpoint["patches"].values()))
            if r["cell"] == "packet_on":
                self.assertEqual([s["locations"]["trace"]["rows"] for s in endpoint["stages"]], [48]*4)
                self.assertEqual(native["locations"]["attention"]["rows"], 1)
                self.assertEqual(native["locations"]["trace"]["all_rows"], 48)
                self.assertEqual(native["locations"]["trace"]["direct"]["groups"], 48)
                self.assertEqual(endpoint["patches"]["trace"], endpoint["patches"]["oracle"])
        runs[-1]["rows"][-1]["model"] = "changed"
        with self.assertRaisesRegex(ValueError, "Calibration mismatch"):
            verify(runs)
        native["locations"]["trace"]["wrong_row_correct"] += 1
        with self.assertRaisesRegex(ValueError, "identities"):
            verify_stage(native)
