import json
from pathlib import Path
import unittest

from sss.records import file_sha256
from tools.residual.reader_evidence import smoke

REPORT = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/smoke.jsonl"


class SmokeEvidence(unittest.TestCase):
    def test_counts_and_coverage(self):
        rows = list(map(json.loads, REPORT.read_bytes().splitlines()))
        self.assertEqual(file_sha256(REPORT), "f629f18df84a6ef55028f0f49c93445f6bad4270d58429076d36fec1a061654e")
        smoke(rows)
        final = [r["rows"][-1] for r in rows]
        self.assertEqual([r["fit"] for r in final], [48, 314])
        self.assertEqual([r["validation"]["pairs"]["stages"][-1]["exact"] for r in final], [16, 76])
        for row in final:
            self.assertNotIn("confirmation", row)
            for point in row["validation"].values():
                self.assertNotIn("groups", point)
                self.assertEqual(point["stages"][-1]["strict"], 0)
        with self.assertRaises(ValueError):
            smoke(rows[:1])
        final[-1]["validation"]["pairs"]["stages"][-1]["edits"]["switch"]["both"] = 180
        with self.assertRaisesRegex(ValueError, "pair"):
            smoke(rows)
