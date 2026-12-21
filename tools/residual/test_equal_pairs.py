import unittest

from .equal_pairs import measure, oracle, quartet


class Equal(unittest.TestCase):
    def test_matching(self):
        self.assertEqual(
            quartet("a", "b"), [("a", "a"), ("a", "b"), ("b", "a"), ("b", "b")]
        )
        with self.assertRaises(ValueError):
            quartet("hi", "ab")
        self.assertEqual(
            measure(list(b"ynny"), [2, -2, -2, 2]), [4, 1, 2, 2, 4, 4, 2, -2, -2, 2]
        )

    def test_shortcut(self):
        for s in (b"yyyy", b"ynyn", b"yynn", b"nnnn"):
            self.assertEqual(measure(list(s), [int(i == 121) for i in s])[:2], [2, 0])
            self.assertEqual(measure(list(s), [int(i == 121) for i in s])[4], 0)
        self.assertEqual(measure(list(b"xxxx"), [0] * 4), [0] * 10)

    def test_threshold(self):
        self.assertEqual(oracle([[1, 0, 0, 1], [5, 4, 4, 5]]), (1, 6))
        self.assertEqual(oracle([[1, 1, 1, 1]]), (0, 2))
