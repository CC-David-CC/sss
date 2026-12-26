"""The bounds refer to reindexing saved outputs, without executing a new reader."""

from itertools import product
import unittest

from tools.residual.reader_ba_access import audit, bounds


class Access(unittest.TestCase):
    def test_all_small_response_maps(self):
        # Each of two operations permutes three payloads. Relabel the oracle
        # as identity. Include an invalid stop represented by the fourth code.
        for answers in product(range(4), repeat=6):
            right = [int(y == i % 3) for i, y in enumerate(answers)]
            wrong = [int(y == (i-1) % 3) for i, y in enumerate(answers)]
            row = bounds(6, sum(right))
            for k in (0, 3):
                self.assertLessEqual(row["low"], sum(right[k:k+3]))
                self.assertGreaterEqual(row["high"], sum(right[k:k+3]))
                self.assertLessEqual(sum(wrong[k:k+3]), row["wrong_max"])
            self.assertEqual(row["all_programs"], sum(right)*2)
        for n, c in ((5, 0), (0, 0), (6, 7), (6, -1)):
            with self.assertRaises(ValueError):
                bounds(n, c)

    def test_originals_and_controls(self):
        result = audit()
        for seed, c in ((7613, 1144), (7614, 1145)):
            row = result[seed, "packet_route"]
            self.assertEqual((row["correct"], row["low"], row["high"], row["wrong_max"]),
                             (c, c-576, 576, 1152-c))
        for k, v in result.items():
            if k not in ((7613, "packet_route"), (7614, "packet_route")):
                self.assertLess(v["high"], 0.9*576)
                self.assertEqual(v["retained"], 0)
