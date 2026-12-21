import unittest

from tools.residual.equality_probe import classify, panel, verify


class Probe(unittest.TestCase):
    def test_balance(self):
        groups = list(panel([]))
        self.assertEqual(len(groups), 144)
        for length, pos, _, rows in groups:
            for i, r in enumerate(rows):
                verify(r)
                _, a, b = r["items"][0]["content"][0]["text"].splitlines()
                self.assertEqual(len(a), length)
                self.assertEqual(
                    [j for j in range(length) if a[j] != b[j]],
                    [pos] if i in (1, 2) else [],
                )
        with self.assertRaises(ValueError):
            list(panel([groups[0][3][0]["id"]]))

    def test_score(self):
        self.assertEqual(classify(["yes"] * 4)["correct_pairs"], 0)
        self.assertEqual(classify(["yes", "no", "no", "yes"])["perfect"], 1)
        self.assertEqual(classify(["no", "yes", "yes", "no"])["reversed_pairs"], 2)
        self.assertEqual(classify(["other"] * 4)["constant"], 0)
