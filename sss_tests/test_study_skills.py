"""Keep rotating questions and fixed-case survival separate in the final comparison."""

import csv
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.residual import study_skills as study


class StudySkills(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dense = study.dense_rows()
        cls.t3 = study.continuations()
        cls.results = list(study.comparison(cls.dense, cls.t3))

    def test_coverage(self):
        self.assertEqual((len(self.dense), len(self.t3), len(self.results)), (63, 126, 21))
        self.assertEqual(sum(x["fixed_n"] for x in self.results), 675*3)
        for x in self.results:
            self.assertEqual((x["dense_n"], x["t3_n"]), (1536, 384))
            self.assertEqual(x["fixed_n"], 105 if x["skill"] == "needle" else 96)

    def test_lookup_denominators(self):
        [item] = [x for x in self.results if x["skill"] == "lookup"]
        self.assertEqual((item["dense_fresh"], item["dense_familiar"]), (137, 1466))
        self.assertEqual((item["k2_new_kept"], item["k3_new_kept"]), (0, 0))

    def test_retention(self):
        for k, kept, lost in [(2, (0, 4, 1), (0, 14, 12)), (3, (21, 40, 34), (37, 29, 23))]:
            for seed, n, m in zip(study.SEEDS, kept, lost, strict=True):
                rows = [r for r in self.t3 if (r["k"], r["seed"]) == (k, seed)]
                self.assertEqual(n, sum(r["new_kept"] for r in rows))
                self.assertEqual(m, sum(r["new_lost"] for r in rows))
                for r in rows:
                    self.assertEqual(r["fixed_32"] - r["fixed_16"],
                                     r["new_kept"] + r["late"] - r["lost_since_start"])
                    self.assertNotIn("fresh_retained", r)
                    self.assertLessEqual(r["new_kept"]+r["new_lost"], r["fixed_24"])

    def test_clock(self):
        self.assertEqual(study.rate(21, 2601), "8.073818")
        with self.assertRaises(ValueError):
            study.rate(0, 0)
        with self.assertRaises(ValueError):
            study.rate(-1, 1)

    def test_seed_specific_cost_can_reverse_a_count_win(self):
        first = dict(new_kept=10, seconds=2145)
        second = dict(new_kept=11, seconds=2601)
        self.assertEqual(study.compare_rates(first, second), "↓")
        self.assertEqual(study.compare_rates(second, first), "↑")
        self.assertEqual(study.compare_rates(first, dict(new_kept=20, seconds=4290)), "=")

    def test_reject_wrong_support_or_clock(self):
        for field in ("fixed_n", "rotating_n", "seconds"):
            changed = [dict(self.t3[0], **{field: 0}), *self.t3[1:]]
            with self.subTest(field=field), self.assertRaises(ValueError):
                list(study.comparison(self.dense, changed))

    def test_no_replacement_or_pooling(self):
        for windows, runs in [(self.dense[:-1], self.t3),
                              (self.dense, self.t3[1:]+self.t3[1:2])]:
            with self.assertRaises(ValueError):
                list(study.comparison(windows, runs))

    def test_replay_and_refuse_overwrite(self):
        content = study.encode(self.results)
        self.assertEqual(len(list(csv.DictReader(StringIO(content.decode())))), 21)
        files = {"counts.csv": content}
        with TemporaryDirectory() as d:
            base = Path(d)
            study.emit(base, files, write=True)
            study.emit(base, files)
            with self.assertRaises(ValueError):
                study.emit(base, files, write=True)
            with self.assertRaises(ValueError):
                study.emit(base, {"counts.csv": b"broken"})
