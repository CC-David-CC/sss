import unittest

from tools.residual.reader_credit import cells, contrast, design, retained


class CreditScreen(unittest.TestCase):
    def test_retention_keeps_the_table_together(self):
        a, b = [0]*1152, [0]*1152
        for i in (1, 2, 23, 24, 1151):
            a[i] = 1
        for i in (2, 23, 24, 25, 1151):
            b[i] = 1
        self.assertEqual(retained(a, b), [2, 1]+[0]*45+[1])
        for bad in (b[:-1], b+[1], [True]*1152, [2]*1152):
            with self.assertRaises(ValueError):
                retained(a, bad)

    def test_resample_matched_tables(self):
        x = [24, 1]*24
        self.assertEqual(contrast(x, x), dict(delta=0, low=0, high=0))
        self.assertEqual(contrast([3]*48, [6]*48), dict(delta=-144, low=-144, high=-144))
        change = contrast(x, x[::-1])
        self.assertEqual(change["delta"], 0)
        self.assertLess(change["low"], 0)
        self.assertGreater(change["high"], 0)
        for bad in (x[:-1], [25]*48, [0.]*48):
            with self.assertRaises(ValueError):
                contrast(bad, x)

    def test_design_and_negative_exposures(self):
        self.assertEqual(len(set(cells("later"))), 14)
        self.assertEqual(cells("route"), ["packet_baseline", "sequence_baseline", "packet_route",
                                          "sequence_route", "packet_route_shift", "sequence_route_shift"])
        pins, overlaps = design()
        self.assertEqual(pins["order"], "3fe7c76b6460f88cedc5ed71e64238b86d7de71066773b375241400085fa162e")
        self.assertEqual(len(overlaps), 6)
        self.assertEqual(overlaps[-1], [370/4608, 200/4608])
