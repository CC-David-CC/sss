import unittest

from tools.residual.memory_coverage import census, compare


class QuestionOverlap(unittest.TestCase):
    def test_word_order_and_counts(self):
        practice = ((1, 2), (1, 2), (3, 4))
        probes = [(1, 2), (1, 2), (2, 1), (3, 2), (1, 5, 5), (5, 6)]
        self.assertEqual(compare(practice, iter(probes)), (6, 2, 4, 2))

    def test_reference_replay_and_splits(self):
        with self.assertRaises(ValueError):
            list(census(17))
        rows = {name: values for name, *values in census(16)}
        self.assertEqual(rows["composition"][:2], [32, 0])
        self.assertEqual(rows["composition"][4:], [0, 3, 29])
        self.assertEqual(rows["atomic"][4:], [8, 112, 8])
        for name in ("schema", "wording", "combined"):
            self.assertEqual(rows[name][1:3], [0, 0])
        for n, exact, covered, _, zero, one, two in rows.values():
            self.assertEqual(n, zero + one + two)
            self.assertTrue(0 <= exact <= covered <= n)
