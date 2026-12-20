"""Curve exports require paired, finite, aggregate data."""

import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree
from sss.suites.ascii_school.curves import export, points


class Curves(unittest.TestCase):
    def setUp(self):
        self.study = dict(
            initial=["a", "b", "c"],
            looks=[],
            observations=[
                [
                    dict(
                        round=1,
                        exact=i,
                        fresh=i,
                        skills={"ascii.count": i},
                        fresh_skills={"count": i},
                        fresh_panel="same",
                        tokens=5000,
                        seconds=1,
                        peak=1024,
                        retained=0,
                        lost=0,
                        gained=i,
                        protected_lost=0,
                        training_tps=5000,
                        decode_tps=100,
                        validation_loss=2,
                        fresh_loss=2,
                        train_loss=3,
                        secret="private_fixture",
                    )
                ]
                for i in range(3)
            ],
        )

    def test_outputs(self):
        with TemporaryDirectory() as d:
            dest = Path(d) / "study"
            export(self.study, dest)
            ElementTree.parse(dest / "curves.svg")
            for p in dest.iterdir():
                self.assertNotIn("private_fixture", p.read_text())
            with (dest / "rounds.csv").open() as f:
                self.assertEqual(len(list(csv.DictReader(f))), 3)

    def test_mismatch(self):
        for key, value in [
            ("fresh_panel", "wrong"),
            ("decode_tps", float("nan")),
            ("fresh", 10),
        ]:
            row = self.study["observations"][1][0]
            before = row[key]
            row[key] = value
            with self.assertRaises(ValueError):
                list(points(self.study))
            row[key] = before

    def test_pre_intervention_weights(self):
        from copy import deepcopy
        from sss.suites.ascii_school.paired import compare

        for rows in self.study["observations"]:
            rows[0].update(selection="same", candidate="a")
        b = deepcopy(self.study)
        row = b["observations"][0][0]
        row["candidate"] = "b"
        with self.assertRaises(ValueError):
            compare(self.study, b)
        row["selection"] = "changed"
        self.assertEqual(
            [r["first_changed"] for r in compare(self.study, b)], [1, None, None]
        )

    def test_token_budget_uses_latest_affordable_round(self):
        from copy import deepcopy
        from sss.suites.ascii_school.paired import compare

        for rows in self.study["observations"]:
            rows[0].update(selection="same", candidate="a")
            rows.append(dict(rows[0], round=2, tokens=10000))
        b = deepcopy(self.study)
        for rows in b["observations"]:
            rows[1].update(selection="changed", tokens=10001)
        self.assertEqual(
            [r["under_budget_round"] for r in compare(self.study, b)], [1] * 6
        )

    def test_paired_window(self):
        from sss.suites.ascii_school.paired import skill_changes

        for rows in self.study["observations"]:
            rows[0].update(selection="same", candidate="a")
        with self.assertRaises(ValueError):
            skill_changes(self.study, self.study, 2)
        rows = skill_changes(self.study, self.study, 1)
        self.assertEqual([r["balanced_fresh"] for r in rows], [0, 1, 2])
