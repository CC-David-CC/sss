import json
import unittest

from sss.records import file_sha256
from tools.residual.structured_wave import PUBLIC, audit


class FrozenWave(unittest.TestCase):
    def test_confirmation_and_binding(self):
        path = PUBLIC.with_name("wave.jsonl")
        self.assertEqual(file_sha256(path), "7628ad19ef2c8af4344353507175c7e74903e12a11c7877e34f88967959d5ea8")
        runs = list(map(json.loads, path.read_bytes().splitlines()))
        audit(runs)
        self.assertEqual([r["sustained"]["new"] for r in runs], [46, 0, 0])
        points = [r["fresh"] for r in runs]
        self.assertEqual([p["stages"][-1]["groups"] for p in points], [96, 0, 0])
        self.assertEqual([p["locator"][-1]["locations"]["trace"]["all_rows"] for p in points],
                         [96, 74, 96])
        self.assertEqual(points[2]["stages"][-1]["common"]["most_common"], 768)
        points[0]["model"] = points[2]["model"]
        with self.assertRaisesRegex(ValueError, "fresh assessment"):
            audit(runs)
