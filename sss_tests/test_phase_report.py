import unittest
from sss.suites.ascii_school.phase_report import phases


class PhaseReport(unittest.TestCase):
    def test_unknown_evaluation(self):
        self.assertIsNone(phases({"peak_bytes": 4}, {"peak": 5})["evaluation_bytes"])

    def test_validate(self):
        receipt = {"peak_bytes": 4}
        for evaluation in (3, 5):
            row = dict(
                peak=max(4, evaluation), training_peak=4, evaluation_peak=evaluation
            )
            self.assertEqual(phases(receipt, row)["evaluation_bytes"], evaluation)
            for key in row:
                with self.assertRaises(ValueError):
                    phases(receipt, {**row, key: 0})
