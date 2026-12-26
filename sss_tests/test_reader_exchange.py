import unittest

from tools.residual.reader_exchange import interval, pair, turnover


class ExchangeAudit(unittest.TestCase):
    def test_joint_hits_are_bounded(self):
        row = dict(base=44, inherit=30, retain=10, inherit_given_correct=28, retain_given_correct=9,
                   donor=[32, 31], own=[11, 14], flips=[32, 29], margin=[-1., 2.])
        pair(row, 44, False)
        for edit in (dict(flips=[27, 33]), dict(donor=[29, 31]), dict(own=[17, 14]),
                     dict(inherit_given_correct=20), dict(margin=[1., float("nan")])):
            with self.assertRaises(ValueError):
                pair(row | edit, 44, False)
        with self.assertRaises(ValueError):
            pair(row, 44, True)
        equal = dict(row, own=row["donor"], retain=30, retain_given_correct=28)
        pair(equal, 44, True)
        with self.assertRaises(ValueError):
            pair(equal, 44, False)

    def test_paired_changes(self):
        turnover(dict(retained=44, lost=1, gained=3), 45, 47)
        interval(dict(delta=-4, low=-8, high=-1), -4)
        with self.assertRaises(ValueError):
            turnover(dict(retained=43, lost=2, gained=4), 45, 47)
        with self.assertRaises(ValueError):
            interval(dict(delta=-4, low=-8, high=-1), 4)
