"""Post-hoc order and handoff controls on one deterministic table. No model or remote files."""

import unittest
from copy import deepcopy

from sss.records import digest
from sss.suites.ascii_school.learned.comparisons import ScoreRow
from sss.suites.ascii_school.learned.curriculum import bank, maps_for
from sss.suites.ascii_school.learned.grading import grade, groups
from sss.suites.ascii_school.structured_teaching import PAYLOAD, STOP
from tools.residual.learned.command_pairs import (compare_orders, inspect, late_pairs,
                                                  paired_orders, signature, turnover)


def fixture(episodes, edit="none"):
    grid, events = list(groups(episodes)), []
    for _, views in grid:
        for j, (i, key, ops, _) in enumerate(views):
            fn = maps_for(episodes[i])
            a, b = sorted(ops) if edit == "sort" else ops
            if edit == "row" and j == 3:
                a ^= 1
            if edit == "second" and j == 5:
                b ^= 1
            value = fn[a][key]
            if edit == "bad_answer_key":
                value = (value+1) % 12
            first = [1, 0, a, 0, 0, key, value, STOP, 1, 1]
            if edit == "early":
                events.append([[1, 0, 0, 0, 1, key, value+PAYLOAD, STOP, 1, 1]])
                continue
            source = int(edit != "reset")
            register = value if source else key
            final = (fn[b][register]+int(edit == "bad_value")) % 12 + PAYLOAD
            events.append([first, [1, 0, b, source, 1, register, final, STOP, 1, 1]])
    scores, flags, _ = grade(episodes, grid, events, "binary")
    return dict(scores=scores, groups=[[*k, flags[k]] for k, _ in grid],
                ids=digest([k for k, _ in grid]), events=events, decisions=digest(events),
                assisted=False, shifted=False, cost=dict(method="offline_join", calls=sum(map(len, events))))


class Commands(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = bank("validation", binary=True)[:1]
        cls.raw = fixture(cls.data)

    def measure(self, edit):
        row = fixture(self.data, edit)
        return inspect(self.data, row, ScoreRow(row))

    def test_ordered(self):
        counts, correct = self.measure("none")
        self.assertEqual(len(correct), 12)
        self.assertTrue(all(correct.values()))
        paired = counts["order"]
        self.assertEqual((paired["pairs"], paired["ordered"], paired["all_four"]), (12, 12, 12))
        self.assertEqual(paired["distinct_choices"], {"4": 12})
        self.assertEqual(paired["same_choices"], 0)
        for row in counts["programs"].values():
            self.assertEqual((row["correct_commands"], row["commands_all_views"], row["strict"]), (72, 12, 12))

    def test_sorting_is_not_ordered_execution(self):
        counts, _ = self.measure("sort")
        pair = counts["order"]
        self.assertEqual((pair["both_issue_AB"], pair["same_completed"], pair["ordered"]), (12, 12, 0))
        self.assertEqual(pair["distinct_choices"], {"3": 12})
        self.assertEqual(counts["programs"]["AA"]["original_commands"], 12)
        self.assertEqual(counts["programs"]["AA"]["commands_all_views"], 0)

    def test_early_matches_are_separate(self):
        row = self.measure("early")[0]["order"]
        self.assertEqual((row["same_choices"], row["same_completed"], row["missing_either"]), (12, 0, 12))
        self.assertEqual(row["ordered"], 0)

    def test_same_register_value_does_not_excuse_wrong_source(self):
        row = self.measure("reset")[0]
        self.assertEqual(row["programs"]["BA"]["issued_BA"], 12)
        self.assertEqual(row["order"]["ordered"], 0)
        self.assertEqual(row["programs"]["BA"]["correct_commands"], 0)

    def test_wrong_reader_replies_are_counted(self):
        for edit in ("bad_value", "bad_answer_key"):
            cells = self.measure(edit)[0]
            self.assertEqual(cells["order"]["ordered"], 12)
            for row in cells["programs"].values():
                self.assertEqual((row["commands_all_views"], row["failed_despite_commands"], row["strict"]),
                                 (12, 12, 0))

    def test_every_view_counts(self):
        for kind in ("row", "second"):
            row = self.measure(kind)[0]["programs"]["BA"]
            self.assertEqual((row["original_commands"], row["correct_commands"], row["strict"]), (12, 60, 0))
            self.assertEqual(row["same_under_row_reordering"], 0 if kind == "row" else 12)

    def test_missing_instruction(self):
        self.assertRaises(ValueError, paired_orders, {(0, 1): {"AB": ()}})

    def test_missing_step(self):
        self.assertRaises(ValueError, signature, self.raw["events"][0][:1], 0, (0, 0))

    def test_reject_wrong_handoff_even_after_rehash(self):
        raw = deepcopy(self.raw)
        raw["events"][0][1][5] = (raw["events"][0][1][5]+1) % 12
        raw["decisions"] = digest(raw["events"])
        self.assertRaises(ValueError, inspect, self.data, raw, ScoreRow(raw))

    def test_changed_outcomes(self):
        raw = deepcopy(self.raw)
        raw["scores"]["BA"]["strict"] -= 1
        self.assertRaises(ValueError, inspect, self.data, raw, ScoreRow(raw))

    def test_changed_calls(self):
        raw = deepcopy(self.raw)
        raw["events"][0][0][2] ^= 1
        self.assertRaises(ValueError, inspect, self.data, raw, ScoreRow(self.raw))

    def test_no_interventions(self):
        for field in ("assisted", "shifted"):
            row = dict(self.raw, **{field: True})
            self.assertRaises(ValueError, inspect, self.data, row, ScoreRow(row))

    def test_same_total_different_groups(self):
        self.assertEqual(turnover({0: True, 1: False}, {1: True, 0: False}),
                         dict(n=2, kept=0, lost=1, gained=1, neither=0))
        self.assertRaises(ValueError, turnover, {1: True}, {2: True})
        self.assertRaises(ValueError, turnover, {1: 1}, {1: True})

    def test_retained_pair_contrast(self):
        early = {(table, key): True for table in range(2) for key in range(12)}
        control = late_pairs(early, {k: False for k in early})
        treatment = late_pairs(early, {k: k[0] == 1 for k in early})
        data = compare_orders(control, treatment)
        self.assertEqual((data["gained"], data["lost"], data["neither"]), (12, 0, 12))
        self.assertEqual(data["delta"]["tables"], 2)
        self.assertEqual(data["delta"]["mean"], .5)
        self.assertEqual(data["delta"]["interval"], [0., 1.])

    def test_incomplete_table_or_different_keys(self):
        row = {(0, k): True for k in range(12)}
        bad = {(0, k): True for k in range(11)}
        self.assertRaises(ValueError, compare_orders, bad, bad)
        self.assertRaises(ValueError, compare_orders, row, bad)

    def test_answer_changes_do_not_redefine_the_comparison(self):
        normal = self.measure("none")[1]
        loss = self.measure("bad_value")[1]
        self.assertEqual(compare_orders(normal, loss)["delta"]["mean"], 0.)
        self.assertEqual(compare_orders(loss, normal)["retained"], 12)
