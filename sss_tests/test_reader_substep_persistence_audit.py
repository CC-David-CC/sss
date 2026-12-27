import unittest

from tools.residual.reader_substeps_persistence import acquisition, report, value_loss


class PersistenceAudit(unittest.TestCase):
    def test_overlapping_acquisition_windows(self):
        passed = (2189, 1556)
        for missed in ((2188, 1728), (2304, 1555)):
            self.assertEqual(acquisition([missed, passed, passed]), "later")
            self.assertEqual(acquisition([passed, passed, missed]), "earlier only")
            self.assertEqual(acquisition([passed, missed, passed]), "unresolved")
        self.assertEqual(acquisition([passed]*3), "sustained")
        for invalid in ([passed]*2, [passed, (2305, 1728), passed]):
            with self.assertRaises(ValueError):
                acquisition(invalid)

    def test_loss_requires_the_original_gate_and_two_low_boundaries(self):
        def field(n):
            return {"fields": {"26": {"change": {"retained": n}}}}
        prefix = dict(validation=field(1037), fresh=field(1037))
        self.assertTrue(value_loss(prefix, [575, 0]))
        self.assertFalse(value_loss(prefix, [576, 0]))
        self.assertFalse(value_loss(prefix, [0, 576]))
        for panel in prefix:
            self.assertEqual(value_loss(dict(prefix, **{panel: field(1036)}), [0, 0]), "—")
        with self.assertRaises(ValueError):
            value_loss(prefix, [0, -1])

    def test_rebuild_known_boundaries_without_deciding_future_persistence(self):
        from tools.residual.reader_substeps_trajectories import ROOT

        result = report(73728)
        self.assertEqual(set(result), {"intervals", "answers"})
        body = (ROOT.parent.parent/"SUBSTEPS-PERSISTENCE.md").read_text()
        for part, n in (("intervals", 9), ("answers", 18)):
            self.assertEqual(len(result[part].splitlines()), n+2)
            self.assertIn(result[part], body)
        self.assertIn("|7612|49152|omitted|576|246–247|575|246|329|1|", result["answers"])
        self.assertIn("|7614|73728|396|161|2265|1670|False|False|", result["intervals"])
        with self.assertRaises(ValueError):
            report(92160)
