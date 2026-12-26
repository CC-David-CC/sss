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

    def test_second_rotation_and_competition(self):
        from tools.residual.reader_mixed import audit as mixed
        root = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired"
        a, b = root/"readback2.jsonl", root/"mixed2.jsonl"
        self.assertEqual(file_sha256(a), "9739323506292359c26b66fdc1e79135cb41da23a85ba1c1c19a67b603ca2574")
        self.assertEqual(file_sha256(b), "5aaab63634a16bb41d184a902bb12a461fdfef8bb7b5667ff51dc53d8dac872b")
        sources, first, second = read(root/"ground2.jsonl"), read(a), read(b)
        audit(first, sources, 2)
        mixed(second, sources, 2)
        for row in first:
            for v in row["results"].values():
                self.assertFalse(any(any(d.values()) for d in v["gpu_disagreement"].values()))
        extra = [r["results"]["extra"] for r in first]
        self.assertEqual([e["reads"]["hard"]["score"]["strict"] for e in extra], [48, 0, 0, 0, 0, 0])
        self.assertEqual([e["reads"]["helper"]["score"]["strict"] for e in extra], [48, 0, 29, 0, 0, 0])
        data = [r["scores"] for r in second]
        self.assertEqual([s["free"]["strict"] for s in data], [38, 0, 0, 0, 0, 0])
        self.assertEqual([s["reads"]["hard"]["score"]["strict"] for s in data], [117, 0, 32, 0, 0, 0])
        self.assertEqual([s["reads"]["helper"]["score"]["strict"] for s in data], [192, 0, 186, 0, 0, 0])
