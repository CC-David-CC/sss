"""Check the clock, turnover, units and published staged-reader learning curves."""

import csv
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree

from tools.residual.reader_learning_windows import (
    BA, FRESH, PRACTICE, SEEDS, STEP, check_pair, interval, number, outputs, records, save, status, timing,
)


P = (2189, 1556)
LOW = (2188, 1555)


class Timing(unittest.TestCase):
    def test_two_passes_then_loss_then_recovery(self):
        c = timing([P, P, LOW, P])
        self.assertEqual([c[k] for k in ("joint_first", "first_pair_start", "first_confirmed")],
                         [36864, 36864, 49152])
        self.assertEqual(c["joint_recoveries"], "73728")
        self.assertEqual(status(c), "Recovered")
        self.assertFalse(c["final_pair"])
        self.assertTrue(c["final_unconfirmed"])
        self.assertEqual(status(timing([P, P, LOW, P, P])), "Confirmed")

    def test_familiar_does_not_require_seen_and_fresh_crossings_together(self):
        c = timing([(2189, 1555), (2190, 1555), P, P])
        self.assertEqual(c["fresh_minus_practice"], 2*STEP)
        self.assertEqual(c["first_confirmed"], 73728)
        self.assertEqual(c["first_pair_start"], 61440)
        self.assertEqual(c["joint_recoveries"], "")
        c = timing([(2188, 1556), (2189, 1555)])
        self.assertIsNone(c["joint_first"])
        self.assertEqual(c["fresh_minus_practice"], -STEP)
        self.assertEqual(status(c), "Below target")

    def test_near_passes_and_single_endpoint(self):
        c = timing([LOW, LOW, LOW, P])
        self.assertIsNone(c["first_confirmed"])
        self.assertTrue(c["final_unconfirmed"])
        self.assertEqual(status(c), "First pass")
        self.assertIsNone(timing([LOW, LOW])["fresh_minus_practice"])
        c = timing([P, LOW, P, LOW, P])
        self.assertEqual(c["joint_recoveries"], "61440 86016")
        self.assertIsNone(c["first_confirmed"])

    def test_bad_inputs(self):
        for points in ([], [P], [P, (PRACTICE+1, 0)], [P, (1, FRESH+1)], [P, (-1, 0)], [P, (True, 1)]):
            with self.subTest(points=points), self.assertRaises(ValueError):
                timing(points)
        for step in (61440, 73728.0, 85000, 110592):
            with self.subTest(step=step), self.assertRaises(ValueError):
                records(step)
        for bad in (True, -1, float("inf"), float("nan")):
            with self.assertRaises(ValueError):
                number(bad)

    def test_interval_units(self):
        self.assertEqual(interval(0, BA, BA), (576, 8.13802))
        self.assertEqual(interval(BA, 0, BA), (-576, -8.13802))
        self.assertEqual(interval(1, 1, FRESH), (0, 0))
        for bad in ((0, 0, 0), (7, 1, 6), (0, -1, 1), (1, 1, True)):
            with self.assertRaises(ValueError):
                interval(*bad)

    def test_turnover_needs_a_possible_set_intersection(self):
        def pair(a, b, both, new, lost):
            check_pair({"membership": dict(n=10, strict=a)},
                       {"membership": dict(n=10, strict=b),
                        "change": dict(retained=both, gained=new, lost=lost)}, 10)

        pair(6, 8, 4, 4, 2)
        for bad in ((6, 8, 3, 5, 3), (6, 8, 4, 3, 2), (6, 8, 4, 4, 3),
                    (6, 8, 7, 1, -1), (6, 8, 4.0, 4, 2)):
            with self.assertRaises(ValueError):
                pair(*bad)

    def test_saved_report_detects_changed_or_extra_content(self):
        with TemporaryDirectory() as here:
            root = Path(here)/"report"
            files = {"a.csv": "ok\n"}
            save(root, files, check=False)
            save(root, files, check=True)
            with self.assertRaises(FileExistsError):
                save(root, files, check=False)
            (root/"b").touch()
            with self.assertRaises(ValueError):
                save(root, files, check=True)
            (root/"b").unlink()
            (root/"a.csv").write_bytes(b"ok\r\n")
            with self.assertRaises(ValueError):
                save(root, files, check=True)


class Published(unittest.TestCase):
    def test_staged_boundaries_and_graphs(self):
        data = records(73728)
        rows, clocks, windows = data
        self.assertEqual((len(rows), len(clocks), len(windows)), (30, 3, 48))
        self.assertEqual(tuple(c["seed"] for c in clocks), SEEDS)
        self.assertEqual([status(c) for c in clocks], ["Recovered", "Below target", "First pass"])
        self.assertEqual([c["first_confirmed"] for c in clocks], [49152, None, None])
        for seed, delta in zip(SEEDS, (137, -32, 1509), strict=True):
            last = [r for r in rows if r["seed"] == seed and r["family"] == "familiar"][-1]
            self.assertEqual(last["delta_exact"], delta)
            self.assertEqual(last["examples_per_1000"], round(delta*1000/STEP, 5))
            self.assertEqual(last["points_per_1000"], round(delta*100000/STEP/FRESH, 5))
            loss = [r["answer_stop_nats"] for r in windows if r["seed"] == seed][-4:]
            self.assertAlmostEqual(last["train_answer_stop_nats"], sum(loss)/4, places=7)
        self.assertIsNone(rows[0]["retained"])
        self.assertEqual([r["strict"] for r in rows if r["seed"] == 7612 and r["family"] == "omitted"][-3:],
                         [78, 0, 0])
        self.assertEqual(rows[-1]["retained"], 0)
        items = outputs(data)
        for name in ("losses.svg", "accuracy.svg"):
            tree = ElementTree.fromstring(items[name])
            self.assertEqual(tree.get("role"), "img")
            for seed in SEEDS:
                self.assertIn(f"Seed {seed}", items[name])
        self.assertEqual(len(list(csv.DictReader(StringIO(items["readings.csv"])))), 30)
        save(Path("docs/residual/reader-transfer/paired/substeps/learning-73728"), items, check=True)

    def test_second_pass_and_first_practice_fit(self):
        data = records(86016)
        rows, clocks, windows = data
        self.assertEqual((len(rows), len(clocks), len(windows)), (36, 3, 60))
        self.assertEqual([c["practice_first"] for c in clocks], [36864, 86016, 73728])
        self.assertEqual([c["first_confirmed"] for c in clocks], [49152, None, 86016])
        self.assertIsNone(clocks[1]["fresh_first"])
        latest = [r for r in rows if r["total"] == 86016 and r["family"] == "familiar"]
        self.assertEqual([r["exact"] for r in latest], [1708, 151, 1684])
        self.assertEqual([r["exact_both"] for r in latest], [1708, 18, 1684])
        self.assertEqual([r["retained"] for r in latest], [539, 0, 425])
        self.assertEqual((latest[2]["gained"], latest[2]["lost"]), (111, 104))
        items = outputs(data)
        self.assertIn("| 7613 | 1,728 | 173 | 173 | 18 | 0 | 0 | 0 |", items["README.md"])
        self.assertIn("0.777 → 0.165 | 7.141 → 11.564", items["README.md"])
        save(Path("docs/residual/reader-transfer/paired/substeps/learning-86016"), items, check=True)

    def test_two_high_practice_readings_and_low_transfer(self):
        data = records(98304)
        rows, clocks, windows = data
        self.assertEqual((len(rows), len(clocks), len(windows)), (42, 3, 72))
        self.assertEqual([c["final_pair"] for c in clocks], [True, False, True])
        self.assertIsNone(clocks[1]["fresh_first"])
        cells = [r for r in rows if r["seed"] == 7613 and r["family"] == "familiar"]
        previous, latest = cells[-2:]
        self.assertEqual([c["practice_familiar"] for c in cells[-2:]], [2223, 2268])
        self.assertEqual([c["exact"] for c in cells[-2:]], [151, 174])
        self.assertEqual(latest["practice_exact_both"] - previous["practice_exact_both"], 531)
        self.assertEqual(latest["exact_both"] - previous["exact_both"], 3)
        self.assertEqual(latest["fresh_exact_first_only"], 153)
        for r in rows:
            self.assertLessEqual(r["exact_both"] + r["fresh_exact_first_only"], r["exact"])
            self.assertLessEqual(r["practice_exact_both"], r["practice_both_rows"])
        omitted = [r for r in rows if r["total"] == 98304 and r["family"] == "omitted"]
        self.assertEqual([r["strict"] for r in omitted], [0, 0, 2])
        self.assertEqual([r["retained"] for r in omitted], [0, 0, 0])
        items = outputs(data)
        self.assertIn("| 7613 | 982 → 1,496 | 951 → 1,482 | 173 → 184 | 18 → 21 |", items["README.md"])
        save(Path("docs/residual/reader-transfer/paired/substeps/learning-98304"), items, check=True)
