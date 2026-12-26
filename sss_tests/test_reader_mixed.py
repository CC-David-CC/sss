from collections import Counter
from dataclasses import replace
import unittest

from sss.suites.ascii_school.reader_mixed import audit, groups
from sss.suites.ascii_school.reader_ports import SEEDS, alphabet, panels, practice
from sss.suites.ascii_school.reader_transfer import VARIANTS


class Mixed(unittest.TestCase):
    def test_exclusive_and_balanced(self):
        for seed in SEEDS:
            data = groups(seed)
            counts = audit(data, seed)
            self.assertEqual(counts["oracle"], 192)
            self.assertEqual(sum(counts.values()), 192)
            seen = {e.tokens() for split in ("validation", "confirmation") for bank in panels(seed, split).values()
                    for g in bank for e in g.values()}
            for mode in ("grounded", "control"):
                seen.update(e.tokens() for bank in practice(seed, mode) for e in bank)
            symbols = alphabet(seed)
            for name in VARIANTS:
                self.assertFalse(seen.intersection(g[name].tokens() for g in data))
                totals = Counter(g[name].value for g in data)
                self.assertEqual([totals[x] for x in symbols], [8]*12+[32]*3+[0]*3)
                self.assertEqual(Counter(g[name].support() for g in data), {0: 96, 1: 96})
            for g in data:
                e = g["original"]
                self.assertEqual(e.rows, g["switch"].rows)
                self.assertEqual(e.rows[::-1], g["order"].rows)
                self.assertEqual(e.rows[e.support()], g["irrelevant"].rows[e.support()])
                self.assertEqual(e.rows[1-e.support()], g["needed"].rows[1-e.support()])

    def test_wrong_target_rejected(self):
        data = groups(7512)
        data[0]["switch"] = replace(data[0]["switch"], value=data[0]["original"].value)
        with self.assertRaisesRegex(ValueError, "mixed target"):
            audit(data, 7512)


class MixedEvidence(unittest.TestCase):
    def test_frozen_demands(self):
        from pathlib import Path
        from sss.records import file_sha256
        from tools.residual.reader_mixed import audit as verify, read
        root = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired"
        src = root/"mixed1.jsonl"
        self.assertEqual(file_sha256(src), "853658794cdd641e2589b68501712a5e1275fc91d6affc2ea7c5b332f9bbace1")
        anchors, rows = read(root/"ground1.jsonl"), read(src)
        verify(rows, anchors, 1)
        outcomes = [r["scores"] for r in rows]
        self.assertFalse(any(p["free"]["strict"] for p in outcomes))
        self.assertEqual([p["reads"]["hard"]["score"]["strict"] for p in outcomes], [0, 0, 170, 0, 192, 0])
        self.assertEqual([p["demand"]["free"]["extra"]["exact"] for p in outcomes], [12, 0, 0, 0, 4, 0])
        self.assertEqual(outcomes[-1]["direct"]["hard"]["strict"], 192)
        outcomes[2]["demand"]["hard"]["extra"]["base"] = 1
        with self.assertRaisesRegex(ValueError, "prediction counts"):
            verify(rows, anchors, 1)
