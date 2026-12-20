import unittest
from sss.suites.ascii_school.stability import summarize


class Stability(unittest.TestCase):
    def test_transition_counts(self):
        row = summarize(set("abcde"), [set("abd"), set("ab")], [set("ac"), set("acd")])
        self.assertEqual(
            row,
            dict(
                total=5,
                last=3,
                always=2,
                never=2,
                intermittent=1,
                newly_stable=1,
                previously_stable=2,
                stable_both=1,
                stable_to_absent=1,
            ),
        )

    def test_invalid(self):
        for p, c in [([], [set()]), ([set()], []), ([set()], [set("z")])]:
            with self.assertRaises(ValueError):
                summarize(set("abc"), p, c)
