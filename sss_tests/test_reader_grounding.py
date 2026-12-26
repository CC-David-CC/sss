import json
from pathlib import Path
import unittest

from sss.records import file_sha256
from sss.suites.ascii_school.reader_ports import SEEDS, panels
from tools.residual.reader_grounding import audit, counts, gate, interval, layout, progress


class Grounding(unittest.TestCase):
    def test_first_rotation(self):
        p = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/ground1.jsonl"
        self.assertEqual(file_sha256(p), "00c232a9cf632dd710c572d275df018ffd15bfc394c5dbf22031f9c65c1e4e83")
        runs = list(map(json.loads, p.read_bytes().splitlines()))
        audit(runs, 1)
        self.assertEqual([gate(r, "base")["retained"] for r in runs], [20, 95, 192, 156, 192, 192])
        self.assertEqual([gate(r, "extra")["copy"] for r in runs], [32, 0, 48, 0, 48, 0])
        self.assertFalse(any(gate(r, "extra")["retained"] for r in runs))
        for r in runs:
            stage = r["rows"][-1]["confirmation"]["extra"]["stages"][-1]
            self.assertEqual(stage["edits"]["switch"]["both"], 0)
        runs[0]["rows"][-1]["confirmation"]["base"]["pairs"][0] += 1
        with self.assertRaisesRegex(ValueError, "pair counts"):
            audit(runs, 1)

    def test_rotations_and_aligned_pairs(self):
        self.assertEqual(len({x for i in range(1, 5) for x in layout(i)}), 24)
        for seed in SEEDS:
            groups = panels(seed, "confirmation")["extra"]
            self.assertEqual(counts(groups, set(range(8, 17))), [1, 8, 0])
        self.assertEqual(interval([[1, 1, 1]]*3), dict(delta=[3]*3, total=144, low=9, high=9))
        with self.assertRaises(ValueError):
            interval([[1, 1, 1]])

    def test_recovery_requires_a_previous_loss(self):
        point = dict(stages=[dict(strict=3)], change=dict(gained=2, lost=1, retained=1, recovered=1))
        self.assertEqual(progress(point, 2, 3, 48, False), (3, 4))
        with self.assertRaises(ValueError):
            progress(point, 2, 2, 48, False)

    def test_second_rotation(self):
        p = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/ground2.jsonl"
        self.assertEqual(file_sha256(p), "0ab4bfd32f15ac4c801b988de1e328b5f31fe41a3e159df35e8ab9cb488d6fbf")
        runs = list(map(json.loads, p.read_bytes().splitlines()))
        audit(runs, 2)
        self.assertEqual([gate(r, "base")["retained"] for r in runs], [192, 192, 18, 192, 14, 81])
        self.assertEqual([gate(r, "extra")["copy"] for r in runs], [48, 0, 48, 0, 48, 0])
        self.assertFalse(any(gate(r, "extra")["retained"] for r in runs))
        extra = [r["rows"][-1]["confirmation"]["extra"] for r in runs]
        self.assertEqual([v["stages"][-1]["exact"] for v in extra], [24, 0, 23, 0, 0, 0])
        self.assertEqual([v["patches"]["oracle"]["strict"] for v in extra], [48, 0, 0, 0, 0, 0])
        self.assertFalse(any(v["stages"][-1]["edits"]["switch"]["both"] for v in extra))
