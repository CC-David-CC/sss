"""Public checks for the published three-seed study. No model or GPU required."""

import csv
from itertools import groupby
import json
import unittest

from .audit_dense3072 import REPORT, audit, check_group, check_replay, key


class PublishedStudyTests(unittest.TestCase):
    def test_published_counts(self):
        self.assertEqual(audit(), {
            "seed_rounds": 9216, "skill_rows": 193536,
            "previous_fresh_per_168": 135.13, "latest_fresh_per_168": 135.18,
            "latest_fresh_percent": 80.47, "frozen_gains": 5136, "frozen_losses": 5139,
            "lookup_fresh": 137, "lookup_familiar": 1466, "lookup_cases_per_panel": 1536,
            "replay": {"constant_initial_no_tool": 120, "constant_initial_with_tool": 135,
                       "tables_per_condition": 144, "all_six_correct_both_conditions_total": 0},
        })

    def test_bad_panels(self):
        with (REPORT / "rounds.csv").open() as f:
            totals = next(csv.DictReader(f))
        with (REPORT / "skills.csv").open() as f:
            groups = groupby(csv.DictReader(f), key)
            identity, group = next(groups)
            rows = list(group)
        self.assertEqual(identity, key(totals))
        check_group(rows, totals)
        for change in ({"skill": rows[1]["skill"]}, {"fresh_cases": "7"},
                       {"practice_correct": "0"}, {"fresh_correct": "1"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check_group([dict(rows[0], **change), *rows[1:]], totals)
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            check_group(rows[:-1], totals)

    def test_missing_repeated_and_invalid_replay(self):
        with (REPORT / "lookup.jsonl").open() as f:
            rows = [json.loads(line) for line in f]
        for bad in (rows[:-1], rows + rows[:1], [dict(rows[0], constant=49), *rows[1:]]):
            with self.assertRaises(ValueError):
                check_replay(bad)
