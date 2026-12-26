import unittest

from sss.suites.ascii_school.dnpa_comparison import STEPS, fit_match, paired, retained
from sss.suites.ascii_school.dnpa_generalization import family, independent_panels
from sss.suites.ascii_school.dnpa_pairs import panels


class ComparisonTest(unittest.TestCase):
    def test_panel_independence_and_prefix_rule(self):
        old = panels()
        current = independent_panels()
        self.assertEqual([len(group) for group in current.values()], [1536, 192, 192, 192])
        seen = set()
        for groups in (old, current):
            for split, rows in groups.items():
                for i, row in enumerate(rows):
                    if groups is current and split != "practice":
                        trace = row.trace(row.paths[0])
                        self.assertNotIn(trace[-1], trace[:-1])
                    keys = family(row, i, split != "practice")
                    self.assertFalse(keys & seen)
                    seen.update(keys)

    def test_retention_and_fit_support(self):
        def series(nll):
            return {i: dict(training={"fit": {"nll": nll}},
                            heldout={"all_correct": 0, "groups_mask": [0, 1, 0, 1]}) for i in STEPS}
        first = series(.13)
        first[192]["heldout"]["groups_mask"] = [1, 1, 1, 1]
        first[384]["heldout"]["groups_mask"] = [1, 1, 0, 1]
        self.assertEqual(retained(first, "groups"), [1, 0, 0, 0])
        self.assertIsNone(fit_match(first, series(.20)))
        self.assertEqual(fit_match(first, series(.16))["step"], 384)
        effect = paired([[1] * 192, [0] * 192, [-1] * 192])
        self.assertEqual(effect["graph_interval"], [0, 0])
