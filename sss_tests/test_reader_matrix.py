import unittest

from tools.residual.reader_matrix import counts, interval, summary


class Retention(unittest.TestCase):
    def test_parts(self):
        for n in (192, 48):
            a = [0, 1, 1, 1]*(n//4)
            b = [0, 0, 1, 1]*(n//4)
            blocks = counts(a, b, n == 48)
            self.assertEqual(blocks, [8]*(n//16))
            with self.assertRaises(ValueError):
                counts(a[:-1], b, n == 48)

    def test_crossed(self):
        a, b = [[16]*12]*3, [[0]*12]*3
        self.assertEqual(interval(a, b), dict(total=576, delta=576, low=576, high=576))
        self.assertEqual(interval(b, a)["high"], -576)
        with self.assertRaises(ValueError):
            interval(a[:2], b)
        with self.assertRaises(ValueError):
            summary([])
