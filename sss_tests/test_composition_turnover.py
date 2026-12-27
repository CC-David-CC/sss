"""A shifted key may preserve a total without preserving the same successes."""

import unittest

from sss.suites.ascii_school.learned.comparisons import ScoreRow
from sss.suites.ascii_school.structured_teaching import PAYLOAD
from sss_tests.test_composition_actions import saved
from sss_tests.test_composition_instructions import fixture
from tools.residual.learned.online import endpoint_turnover


def observed(fail, edit):
    episodes, desc, events = fixture()
    i = next(i for i, (gid, _) in enumerate(desc) if gid[2] == "BA" and gid[1] == fail)
    event = events[6*i][-1]
    event[6] = PAYLOAD+(event[6]-PAYLOAD+1) % 12
    return ScoreRow(dict(saved(episodes, desc, events), intervention=edit))


class Turnover(unittest.TestCase):
    def test_matched_accuracy_and_changing_ids(self):
        result = endpoint_turnover(observed(0, "unchanged"), observed(1, "shift"))
        row = result["BA"]
        self.assertEqual((row["plain"], row["shifted"], row["changed_ending"]), (11, 11, 2))
        self.assertEqual([row["correctness"][k] for k in ("retained", "lost", "gained", "neither")],
                         [10, 1, 1, 0])
        self.assertEqual(result["familiar"]["correctness"]["retained"], 36)
        self.assertEqual(result["all"]["correctness"]["delta"]["mean"], 0)

    def test_unchanged_misses(self):
        row = endpoint_turnover(observed(0, "unchanged"), observed(0, "shift"))["BA"]
        self.assertEqual(row["correctness"]["neither"], 1)
        self.assertEqual(row["changed_ending"], 0)

    def test_refuse_mixed_panel_and_wrong_treatment(self):
        p, q = observed(0, "unchanged"), observed(1, "shift")
        with self.assertRaises(ValueError):
            endpoint_turnover(q, p)
        q["ids"] = "mismatch"
        with self.assertRaises(ValueError):
            endpoint_turnover(p, q)
