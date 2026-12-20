import unittest
from sss.suites.ascii_school.scaling import plan


class Scaling(unittest.TestCase):
    def test_bounds(self):
        for n in (21, 100, 500, 1000):
            row = plan(n)
            k = row["zero_failure_tests_per_skill"]
            self.assertLessEqual(n * 0.99**k, 0.05)
            self.assertGreater(n * 0.99 ** (k - 1), 0.05)
            self.assertGreaterEqual(row["examples_to_match_mean"] / n, 2048 / 21)
            self.assertAlmostEqual(row["required_step_for_chain"], 0.999)
            self.assertAlmostEqual(row["independent_chain"], 0.904382075, places=8)
            self.assertAlmostEqual(row["union_bound_chain"], 0.9)

    def test_invalid(self):
        for opts in (
            dict(skills=0),
            dict(skills=1, steps=-1),
            dict(skills=1, target=1),
        ):
            with self.assertRaises(ValueError):
                plan(**opts)

    def test_published_figure(self):
        from pathlib import Path
        from xml.etree import ElementTree
        from sss.suites.ascii_school.scaling_chart import chart

        data = chart()
        ElementTree.fromstring(data)
        self.assertEqual(
            data,
            (
                Path(__file__).resolve().parents[1] / "docs/benchmarks/scaling.svg"
            ).read_text(),
        )
        for n in (21, 100, 500, 1000):
            self.assertIn(format(plan(n)["examples_to_match_mean"], ","), data)
        for n in (10, 50):
            self.assertIn(format(plan(21, steps=n)["independent_chain"], ".1%"), data)
