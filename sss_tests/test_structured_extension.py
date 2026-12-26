import unittest

from tools.residual.structured_extension import STEPS, check_one, order, parents


class AnchoredPair(unittest.TestCase):
    def test_1024_epoch_replay(self):
        self.assertEqual(len(STEPS), 28)
        self.assertEqual(STEPS[-2:], (92160, 98304))
        expected = order()
        self.assertEqual(expected, "db8de97dad783695544061e10413f132be78cd9411f6592f535f9ea39e75e2cc")
        for parent in parents():
            self.assertEqual(tuple(r["step"] for r in parent["rows"]), STEPS[:20])
            with self.assertRaisesRegex(ValueError, "Wrong replay"):
                check_one(dict(parent, receipt={}, parent=None), parent, expected)
