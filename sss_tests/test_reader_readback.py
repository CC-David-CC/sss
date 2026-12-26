import unittest
from pathlib import Path

from sss.records import file_sha256
from tools.residual.reader_readback import audit, read


class FrozenDecision(unittest.TestCase):
    def test_paired_reads(self):
        folder = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired"
        path = folder/"readback1.jsonl"
        self.assertEqual(file_sha256(path), "77655a5167cf68beec39a03199af60fd7becfc3b1cf20711c5e2d975317f3867")
        sources = read(folder/"ground1.jsonl")
        rows = read(path)
        audit(rows, sources, 1)
        data = [r["results"]["extra"] for r in rows]
        self.assertEqual([r["reads"]["hard"]["score"]["strict"] for r in data], [0, 0, 24, 0, 48, 0])
        self.assertEqual([r["reads"]["helper"]["score"]["strict"] for r in data], [0, 0, 48, 0, 0, 0])
        for r in rows:
            for q in r["results"].values():
                self.assertTrue(all(not any(d.values()) for d in q["gpu_disagreement"].values()))
        data[-2]["delta"][0] -= 1
        with self.assertRaisesRegex(ValueError, "primary contrast"):
            audit(rows, sources, 1)
        data[-2]["delta"][0] += 1
        rows[0]["endpoint"] = rows[1]["endpoint"]
        with self.assertRaisesRegex(ValueError, "frozen reader"):
            audit(rows, sources, 1)
