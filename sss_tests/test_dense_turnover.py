import unittest

from tools.residual.dense_turnover import transitions


class Turnover(unittest.TestCase):
    def test_same_net(self):
        data = transitions(set("abcd"), [set("ab"), set("ac"), set("ab")])
        self.assertEqual(
            data,
            {
                "items": 4,
                "always": 1,
                "never": 1,
                "variable": 2,
                "gained": 2,
                "lost": 2,
                "net": 0,
            },
        )
        with self.assertRaises(ValueError):
            transitions(set("a"), [set(), set("b")])
        with self.assertRaises(ValueError):
            transitions(set("a"), [set()])
