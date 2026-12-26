import unittest

from sss.records import digest
from sss.suites.ascii_school.reader_address import SEEDS, tables
from sss.suites.ascii_school.reader_depth import schedule
from tools.residual.reader_credit import practice_design
from tools.residual.reader_depth import STEPS, design, matches, schedule as cells


class DepthAudit(unittest.TestCase):
    def test_batch_census(self):
        data = tables()
        for seed in SEEDS:
            expected, fractions = design(data, seed)
            order, draws = schedule(seed)
            self.assertEqual((expected["order"], expected["draws"]), (digest(order), digest(draws)))
            self.assertEqual(len(fractions), len(STEPS)-1)
            self.assertEqual([x[:2] for x in fractions[:6]], practice_design(data, seed)[1])
            for v, a, b in zip(fractions, STEPS[:-1], STEPS[1:], strict=True):
                sub = draws[8*a:8*b]
                self.assertEqual(v[3:], [sub.count(k)/len(sub) for k in range(14, 26)])
        self.assertEqual(len(set(cells(12))), 36)
        with self.assertRaises(ValueError):
            cells(13)

    def test_missing_crossings_and_costs(self):
        def row(i, elapsed, train, score, retained):
            def panel(n):
                return dict(cells=dict(familiar=dict(stages=[dict(strict=n, exact=n)],
                                                     change=dict(retained=retained))))
            return dict(step=i, elapsed=elapsed, scores=dict(validation=panel(score), practice=panel(train)))

        result = matches([row(0, 100, 0, 0, 0), row(96, 301, 384, 4, 0),
                          row(288, 600, 320, 5, 2), row(576, 901, 1200, 8, 3)])
        self.assertIsNone(result["time"][300])
        self.assertEqual(result["time"][600]["retained"], 2)
        self.assertEqual(result["time"][900]["step"], 288)
        self.assertEqual(result["time"][1200]["previous"], 288)
        self.assertEqual(result["fit"][25]["retained_next"], 2)
        self.assertEqual(result["fit"][25]["excess"], 0)
        self.assertEqual(result["fit"][75]["excess"], 48)
        self.assertIsNone(result["fit"][75]["retained_next"])
        self.assertIsNone(result["fit"][95])
