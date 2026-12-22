import unittest

from tools.residual.recent_elapsed import report


class RecentElapsedTests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            dict(seed="4201", round=n, tokens=n * 100, seconds=float(n), exact=0,
                 fresh=1 if n <= 64 else 2, retained=0, lost=0, gained=0,
                 validation_loss=0.5, train_loss=0.25)
            for n in range(1, 129)
        ]
        self.metrics = [dict(r) for r in self.rows[64:]]
        self.logs = {("4201", 128): (128.0, self.metrics)}

    def test_full_interval_and_denominator(self):
        row = list(report(self.rows, self.logs))[0]
        self.assertEqual(row["training_seconds"], 64)
        self.assertEqual(row["runner_seconds"], 128)
        self.assertEqual(row["fresh_gain_per_runner_second"], 1 / 128)

    def test_rejects_changed_logged_metric(self):
        self.metrics[9]["fresh"] = 3
        with self.assertRaises(ValueError):
            list(report(self.rows, self.logs))

    def test_rejects_missing_round(self):
        self.metrics.pop()
        with self.assertRaises(ValueError):
            list(report(self.rows, self.logs))


if __name__ == "__main__":
    unittest.main()
