from itertools import product
import unittest

from tools.residual.reader_substeps_switch_edits import errors, report


class SwitchEdits(unittest.TestCase):
    def test_all_responses_in_four_key_cycle(self):
        truth = tuple(range(4))
        # Token 4 can be wrong regardless of the question.
        for answers in product(range(5), repeat=4):
            right = [a == b for a, b in zip(answers, truth)]
            exact = sum(right)
            changed = [answers[i] != answers[i-1] for i in truth]
            both = sum(right[i] and right[i-1] for i in truth)
            wrong = sum(changed[i] and not right[i] and not right[i-1] for i in truth)
            for reordered in (truth, answers, answers[1:]+answers[:1], (4,)*4):
                stable = [a == b for a, b in zip(answers, reordered)]
                order = sum(a and b for a, b in zip(stable, right))
                limits, same_wrong = errors(4, exact, both, sum(changed), order, 4-sum(stable))
                self.assertLessEqual(limits[0], wrong)
                self.assertGreaterEqual(limits[1], wrong)
                self.assertEqual(same_wrong, sum(a and not b for a, b in zip(stable, right)))

    def test_reject_impossible_or_missing_pairs(self):
        for args in ((4, 3, 1, 3, 2, 2), (4, 2, 2, 1, 1, 1), (4, 2, 1, 3, 2, 3),
                     (4, 3, 2, 4, 1, 1), (4, 3, 2, 3, False, 3)):
            with self.assertRaises(ValueError):
                errors(*args)
        for end in (3072, 8000, 27648):
            with self.assertRaises(ValueError):
                report({}, end)

    def test_matched_6144(self):
        from tools.residual.reader_substeps_field_switch import FORKS, ROOT, load

        runs = {f: load(f, f+6144) for f in FORKS}
        tables = report(runs, 6144)
        self.assertEqual(set(tables), {"practice", "validation", "fresh"})
        self.assertIn("|7614|omitted|24576|47|448|4|358–444|354|21|333|3–4|0|0–1|", tables["fresh"])
        self.assertIn("|1710–1716|1710–1716|1582–1636|", tables["fresh"])
        self.assertIn("|1705–1710|1704–1710|1583–1639|", tables["validation"])
        body = (ROOT/"SWITCH-EDITS.md").read_text()
        for section in tables.values():
            self.assertIn(section, body)
        with self.assertRaisesRegex(ValueError, "Wrong order"):
            report(runs, 9216)
