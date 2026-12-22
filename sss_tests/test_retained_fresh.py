import math
import unittest

from sss.suites.ascii_school import SKILLS
from sss.suites.ascii_school.retained_fresh import compare, report


class RetainedFreshTests(unittest.TestCase):
    def setUp(self):
        self.panel = {f"{skill}-{i}": skill for skill in sorted(SKILLS) for i in range(8)}
        self.skill = sorted(SKILLS)[0]
        self.parent = dict.fromkeys(self.panel, False)
        self.middle = dict.fromkeys(self.panel, False)
        self.later = dict.fromkeys(self.panel, False)
        for index in (0, 1):
            self.parent[f"{self.skill}-{index}"] = True
        for index in (0, 2, 3):
            self.middle[f"{self.skill}-{index}"] = True
        for index in (0, 2, 4):
            self.later[f"{self.skill}-{index}"] = True

    def test_new_answers_persisting_at_later_check_and_net_rate(self):
        rows = list(report(self.panel, self.parent, self.middle, self.later, 10))
        row = next(r for r in rows if r["skill"] == self.skill)
        self.assertEqual(len(rows), 22)
        self.assertEqual((row["middle_gained"], row["middle_lost"]), (2, 1))
        self.assertEqual((row["later_gained"], row["later_lost"]), (1, 1))
        self.assertEqual((row["new_retained_at_later"], row["parent_correct_at_both"]), (1, 1))
        self.assertEqual((row["later_net"], row["new_retained_per_second"], row["later_net_per_second"]), (1, .1, .1))
        total = rows[-1]
        self.assertEqual(total["cases"], 168)
        self.assertEqual(total["new_retained_at_later"], sum(r["new_retained_at_later"] for r in rows[:-1]))

    def test_missing_or_nonboolean_outcomes_are_not_scores(self):
        bad = dict(self.later)
        bad.pop(next(iter(bad)))
        with self.assertRaisesRegex(ValueError, "Missing or invalid"):
            list(report(self.panel, self.parent, self.middle, bad, 1))
        bad = dict(self.later)
        bad[next(iter(bad))] = None
        with self.assertRaisesRegex(ValueError, "Missing or invalid"):
            list(report(self.panel, self.parent, self.middle, bad, 1))

    def test_cost_and_coverage_are_required(self):
        for cost in (0, -1, math.nan, math.inf, True):
            with self.assertRaisesRegex(ValueError, "elapsed"):
                list(report(self.panel, self.parent, self.middle, self.later, cost))
        bad_panel = dict(self.panel)
        bad_panel[next(iter(bad_panel))] = "unknown"
        with self.assertRaisesRegex(ValueError, "skill coverage"):
            list(report(bad_panel, self.parent, self.middle, self.later, 1))

    def test_paired_arms_preserve_question_identity_and_separate_costs(self):
        treated_middle = dict(self.middle)
        treated_middle[f"{self.skill}-3"] = False
        treated_middle[f"{self.skill}-4"] = True
        rows = list(compare(self.panel, self.parent, self.middle, self.later,
                            treated_middle, self.later, 10, 20))
        row = next(r for r in rows if r["skill"] == self.skill)
        self.assertEqual((row["control_only_new_retained"], row["treatment_only_new_retained"],
                          row["both_new_retained"], row["neither_new_retained"]), (0, 1, 1, 6))
        self.assertEqual((row["control_new_retained"], row["treatment_new_retained"]), (1, 2))
        self.assertEqual(row["difference_per_second"], 0)
        incomplete = dict(self.later)
        incomplete.pop(next(iter(incomplete)))
        with self.assertRaisesRegex(ValueError, "Missing or invalid"):
            list(compare(self.panel, self.parent, self.middle, self.later,
                         treated_middle, incomplete, 10, 20))


if __name__ == "__main__":
    unittest.main()
