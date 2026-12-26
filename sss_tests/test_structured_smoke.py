import json
import unittest

from tools.residual.structured_smoke import ROOT, verify


class DevelopmentEvidence(unittest.TestCase):
    def test_smoke_controls_and_failures(self):
        rows = verify(json.loads(ROOT.read_bytes()))
        for row in rows:
            last = row["rounds"][-1]
            free = last["stages"][-1]
            if row["cell"].endswith("_copy"):
                self.assertEqual((free["groups"], free["edits"]["needed"]["both"]), (48, 48))
                self.assertEqual(last["negative"]["permuted"]["groups"], 2)
            else:
                self.assertEqual(free["groups"], 0)
                self.assertEqual(last["patches"]["closed"]["exact"], 4)
        rows[0]["rounds"][-1]["controls"]["dynamic_wrong"]["groups"] = 48
        with self.assertRaisesRegex(ValueError, "control"):
            verify(rows)
