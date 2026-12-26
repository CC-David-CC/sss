import json
import unittest

from sss.records import file_sha256
from tools.residual.audit_structured_calibration import PUBLIC, audit, verify


class StructuredCalibration(unittest.TestCase):
    def test_fixed_development_results(self):
        self.assertEqual(file_sha256(PUBLIC), "14eb357f6960cdffac0662367453df28d6d156dd2a0a48d2b794c8fa1ff89e99")
        runs = audit()
        for run in runs:
            x = run["rows"][-1]
            final = x["stages"][-1]
            for control in ("blind", "constant", "dynamic_wrong", "permuted"):
                self.assertEqual(x["controls"][control][1], 0)
            if run["records"] == 24:
                self.assertFalse(any(s["stages"][-1]["groups"] for s in run["rows"]))
                for name in ("key", "relation", "needed"):
                    self.assertEqual(final["edits"][name]["both"], 0)
            else:
                expected = {"sequence_off": (9, 0, 41, 1), "sequence_on": (10, 0, 28, 1),
                            "packet_off": (40, 16, 48, 0), "packet_on": (13, 0, 18, 5)}
                self.assertEqual((final["exact"], final["groups"], x["patches"]["support"]["exact"],
                                  x["patches"]["wrong"]["exact"]), expected[run["cell"]])

    def test_missing_run_mismatched_checkpoint_and_false_positive(self):
        runs = [json.loads(line) for line in PUBLIC.read_bytes().splitlines()]
        with self.assertRaisesRegex(ValueError, "Missing"):
            verify(runs[1:])
        a = runs[0]["rows"][1]
        saved = a["model"]
        a["model"] = runs[0]["initial"]
        with self.assertRaisesRegex(ValueError, "96-update"):
            verify(runs)
        a["model"] = saved
        a["controls"]["blind"][1] = 1
        with self.assertRaisesRegex(ValueError, "control"):
            verify(runs)
