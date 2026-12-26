import unittest
from pathlib import Path

from sss.records import file_sha256
from tools.residual.reader_layers import audit, check_effect, read


class LayerEffects(unittest.TestCase):
    def test_intervals_and_turnover(self):
        effect = dict(pairs=[2]*12, gained=24, lost=0, retained=5, low=24, high=24, delta=24)
        check_effect(effect, 29, 5)
        for k, v in (("lost", 1), ("pairs", [1]*24), ("high", 25)):
            with self.assertRaises(ValueError):
                check_effect(dict(effect, **{k: v}), 29, 5)

    def test_matching_read_choices(self):
        folder = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired"
        path = folder/"layers1.jsonl"
        self.assertEqual(file_sha256(path), "0dd27d294d4cded9caea67a58474b72d1b0299cf1b5008474e078f4763a35d6f")
        prior = read(folder/"mixed1.jsonl")
        anchors = read(folder/"ground1.jsonl")
        rows = read(path)
        audit(rows, prior, anchors, 1)
        for mode, counts in (("early", [0, 170, 192]), ("late", [0, 0, 0]),
                             ("native_first", [0, 170, 190]), ("native_last", [0, 0, 0])):
            self.assertEqual([r["result"]["scores"][mode]["score"]["strict"] for r in rows[::2]], counts)
        rows[0]["source"] = rows[1]["source"]
        with self.assertRaisesRegex(ValueError, "Changed reference"):
            audit(rows, prior, anchors, 1)
