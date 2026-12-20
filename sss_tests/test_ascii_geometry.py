import unittest
from pathlib import Path
from sss.suites.ascii_school.geometry import parameters, pilot_rows


class Counts(unittest.TestCase):
    def test_against_measured_total(self):
        rows = list(
            pilot_rows(
                Path(__file__).resolve().parents[1] / "docs/benchmarks/ascii-school-v2"
            )
        )
        self.assertEqual(len(rows), 36)
        self.assertTrue(all(r["active_parameters"] <= r["parameters"] for r in rows))
        profiles = {r["profile"]: r for r in rows}
        self.assertEqual(profiles["small"]["active_parameters"], 30482944)
        a, b = profiles["baseline"], profiles["baseline14"]
        self.assertEqual(a["parameters"], b["parameters"])
        self.assertEqual(
            b["active_parameters"] - a["active_parameters"], 6 * 12 * 3 * 1024 * 4864
        )

    def test_invalid(self):
        for shape in ((1, 64, 32, 4, 5, 2, 1), (1, 64, 32, 4, 4, 3, 1)):
            with self.assertRaises(ValueError):
                parameters(shape)
