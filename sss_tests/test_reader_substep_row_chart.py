"""Check each plotted number and denominator against the aggregate fixture."""

import unittest
from xml.etree import ElementTree

from sss_tests.test_reader_substep_row_report import control_fixture
from tools.residual.reader_substeps_row_chart import MILESTONES, SEEDS, render


class RowChart(unittest.TestCase):
    def test_three_layouts_per_seed(self):
        for end, steps in zip(MILESTONES, (2, 4), strict=True):
            grid = control_fixture(end)
            doc = ElementTree.fromstring(render(grid, end))
            labels = [e.text for e in doc.findall(".//{*}text")]
            for arm in ("Original", "Fixed", "Varying"):
                self.assertEqual(labels.count(arm), len(SEEDS)*steps)
            bars = [float(e.get("width")) for e in doc.findall(".//{*}rect") if e.get("x") == "255"]
            self.assertEqual(len(bars), 9*len(SEEDS)*steps)
            index = 0
            for seed in SEEDS:
                self.assertIn(f"Seed {seed}", labels)
                for step in sorted(t for s, arm, t in grid if s == seed and arm == "fixed"):
                    cells = grid[seed, "fixed", step]["rows"][-1]["scores"]["fresh"]["native"]["cells"]
                    last = cells["familiar"]["stages"][-1]
                    ba = cells["omitted"]
                    both, exact = last["edits"]["order"]["both"], last["exact"]
                    self.assertIn(f"{both:,} / {exact:,}", labels)
                    self.assertIn(f'{last["edits"]["key"]["both"]:,}', labels)
                    self.assertIn(f'{ba["membership"]["strict"]} / {ba["change"]["retained"]}', labels)
                    expected = [round(n*330/1728, 3) for n in (1728, exact, both)]
                    self.assertEqual(bars[index:index+9], expected*3)
                    index += 9

    def test_missing_arm_fails(self):
        end = MILESTONES[0]
        grid = control_fixture(end)
        del grid[SEEDS[0], "varying", end]
        with self.assertRaises(ValueError):
            render(grid, end)
