import unittest

from tools.residual.time_target import crossing


class Targets(unittest.TestCase):
    def test_repeated(self):
        rows = [{"round": i, "seconds": i * 2, "fresh": 84} for i in range(1, 34)]
        self.assertIsNone(crossing(rows[:31], 50)["seconds"])
        self.assertEqual(
            crossing(rows, 50), {"round": 32, "seconds": 64, "slipped": False}
        )
        rows[-1]["fresh"] = 83
        self.assertTrue(crossing(rows, 50)["slipped"])
        rows[0]["fresh"] = 83
        self.assertIsNone(crossing(rows, 50)["round"])
        rows[-1]["seconds"] = 1
        with self.assertRaises(ValueError):
            crossing(rows, 50)
