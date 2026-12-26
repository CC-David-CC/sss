import unittest

from sss.suites.ascii_school.reader_address import CELLS
from tools.residual.reader_address import compare, contrasts, metrics, schedule


class AddressAudit(unittest.TestCase):
    def test_rotation_and_terms(self):
        self.assertEqual(schedule(1), [(7612, "packet_route"), (7613, "sequence_route"),
                                       (7614, "sequence_payload")])
        self.assertEqual(len(set(schedule(10))), 30)
        for n in (0, 11):
            with self.assertRaises(ValueError):
                schedule(n)
        for cell in CELLS:
            self.assertEqual(len(metrics(cell)), 7 if cell.startswith("packet") else 11)

    def test_crossed_intervals(self):
        rows = [[0]*48, [6]*48, [12]*48]
        zero = [[0]*48]*3
        self.assertEqual(compare(rows, rows), dict(delta=[0]*3, low=0, high=0))
        self.assertEqual(compare(rows, zero), dict(delta=[0, 288, 576], low=0, high=1728))
        tables = [[24, 0]*24]*3
        c = compare(tables, [x[::-1] for x in tables])
        self.assertEqual(c["delta"], [0]*3)
        self.assertLess(c["low"], 0)
        self.assertGreater(c["high"], 0)
        for bad in (zero[:2], [zero[0][:-1]]*3, [[25]*48]*3, [[False]*48]*3):
            with self.assertRaises(ValueError):
                compare(rows, bad)

    def test_no_imputation(self):
        rows = [[1]*48]*3
        self.assertEqual(contrasts({"packet_route": rows}), {})
        self.assertEqual(len(contrasts(dict.fromkeys(CELLS, rows))), 9)
