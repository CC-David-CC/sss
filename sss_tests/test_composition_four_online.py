"""Exhaustive pair counts come from the same observations as the strict gate."""

import unittest

from sss.suites.ascii_school.learned.comparisons import ScoreRow
from sss_tests.test_composition_actions import saved
from sss_tests.test_composition_instructions import fixture
from tools.residual.learned.online import four_counts, stopped_control


def synthetic(binary=False):
    row = saved(*fixture(binary))
    row.update(counterfactual={}, valid_bridges=0, vector_bytes=0, entropy_nats=None, different=0, received=0)
    return ScoreRow(row)


class FourOnline(unittest.TestCase):
    def test_original_and_six_view_have_separate_counts(self):
        episodes, desc, events = fixture(False)
        index = next(i for i, (gid, _) in enumerate(desc) if gid[2] == "AD")
        events[index*6+1][-1][7] = -1
        row = ScoreRow(saved(episodes, desc, events))
        result = four_counts(row, "balanced")
        self.assertEqual((result["AD"]["original"], result["AD"]["strict"]), (12, 11))
        self.assertEqual(result["BA"]["strict"], 12)
        self.assertEqual(result["all"]["strict"], 191)
        self.assertEqual(result["common"]["strict"], 59)
        self.assertEqual(result["same_table"]["strict"], 96)
        self.assertEqual(result["cross_table"]["strict"], 95)
        self.assertEqual(result["held"]["strict"], 95)
        self.assertEqual(result["familiar"]["strict"], 96)

    def test_return_all_sixteen_without_private_observations(self):
        result = stopped_control({"plain": synthetic()}, arm="balanced")["plain"]
        self.assertEqual(sum(result["counts"][a+b]["groups"] for a in "ABCD" for b in "ABCD"), 192)
        self.assertEqual(result["counts"]["common"]["groups"], 60)
        self.assertNotIn("events", result)
        self.assertNotIn("groups", result)

    def test_reject_changed_counts_at_equal_total(self):
        row = synthetic()
        row["scores"]["DA"]["original"] -= 1
        row["scores"]["AD"]["original"] += 1
        with self.assertRaisesRegex(ValueError, "Wrong path total"):
            four_counts(row, "balanced")

    def test_reject_relabelled_or_incomplete_panel(self):
        row = synthetic()
        (t, k, seq, label), flags = row.members.popitem()
        with self.assertRaisesRegex(ValueError, "complete"):
            four_counts(row, "balanced")
        row.members[t, k, seq, "practice"] = flags
        with self.assertRaisesRegex(ValueError, "complete"):
            four_counts(row, "balanced")

    def test_binary_summary_keeps_its_previous_scope(self):
        row = synthetic(True)
        self.assertEqual(set(stopped_control({"plain": row})["plain"]["counts"]),
                         {"all", "held", "familiar", "BA"})
        with self.assertRaisesRegex(ValueError, "complete"):
            four_counts(row, "balanced")
