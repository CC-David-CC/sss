import json
import unittest

from sss.records import file_sha256
from tools.residual.structured_horizon import PUBLIC, sustained, verify


class LongControls(unittest.TestCase):
    def test_copy_and_negative_controls(self):
        self.assertEqual(file_sha256(PUBLIC), "608aa167abc4e21e21ba65671e8d2dee68b86c5829fbb0c79c9c705f39cc79ab")
        runs = verify(json.loads(PUBLIC.read_bytes()))
        for r in runs:
            row = r["rows"][-1]
            self.assertTrue(r["valid"])
            self.assertEqual(row["stages"][-1]["groups"], 48)
            self.assertEqual(row["patches"]["closed"]["exact"], 4)
            self.assertEqual(row["controls"]["permuted"]["groups"], 2)
        runs[0]["design"]["order"] = "changed"
        with self.assertRaisesRegex(ValueError, "design"):
            verify(runs)

    def test_sustained_gain(self):
        result = sustained([0, 0, 1, 1]*12, [1, 1, 1, 0]*12, [1, 0, 1, 1]*12)
        self.assertEqual(result["net"], 12)
        self.assertEqual(result["recovered"], 12)
        self.assertEqual(result["transient"], 12)
        self.assertEqual(sum(result.values())-result["net"], 48)
        with self.assertRaises(ValueError):
            sustained([0]*48, [0]*47, [1]*48)
