import unittest

from tools.residual.reader_substeps_stalls import cohort, report, triggers


class CheckStalls(unittest.TestCase):
    def test_joint_criteria_at_both_readings(self):
        low = (1151, 431)
        self.assertEqual(triggers([low, low]), (True, False))
        for other in ((1152, 431), (1151, 432), (2189, 1556)):
            for pair in ([low, other], [other, low]):
                self.assertEqual(triggers(pair), (False, False))
        self.assertEqual(triggers([(2189, 1556)]*2), (False, True))
        for high in ((2188, 1556), (2189, 1555)):
            self.assertEqual(triggers([high, (2304, 1728)]), (False, False))
        for bad in ([low], [low]*3, [low, (-1, 0)], [(0, 1729), low]):
            with self.assertRaises(ValueError):
                triggers(bad)

    def test_all_three_histories(self):
        runs = cohort("packet", "staged")
        tables = report(runs)
        self.assertIn("|7612|2302|1727|2288|1693|False|True|False|", tables["gates"])
        self.assertEqual(tables["gates"].count("|True|False|False|"), 2)
        self.assertIn("|7613|49152|familiar|1725|152|152|23|", tables["route"])
        with self.assertRaises(ValueError):
            report({7612: runs[7612]})
        runs[7613] = runs[7614]
        with self.assertRaises(ValueError):
            report(runs)

    def test_frozen_diagnostic(self):
        from tools.residual.reader_substeps_fields import ROOT
        text = (ROOT.parents[1]/"SUBSTEPS-STALLS.md").read_text()
        for table in report(cohort("packet", "staged")).values():
            self.assertEqual(text.count(table), 1)
