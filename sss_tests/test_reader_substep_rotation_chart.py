"""Check both chart horizons using copied historical outcomes as fixtures."""

from copy import deepcopy
import unittest
from xml.etree.ElementTree import fromstring

from sss_tests.test_reader_substep_order_grid import fixture
from tools.residual.reader_substeps_order_grid import cohort, join
from tools.residual.reader_substeps_rotation_chart import ENDS, draw


class RotationChart(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.real = cohort("packet", "staged", ENDS[-1])

    def test_equal_scores(self):
        for end in ENDS:
            old = {s: runs[:end//12288] for s, runs in self.real.items()}
            runs = join(old, fixture(old, end), end)
            root = fromstring(draw(runs, end))
            labels = [element.text for element in root.findall(".//{*}text")]
            self.assertEqual(labels.count("ref"), 5)
            self.assertEqual(labels.count("+0"), 10)
            self.assertEqual(labels.count("1/3"), 5)
            self.assertEqual(len(root.findall(".//{*}rect")), 126)
            with self.assertRaises(ValueError):
                draw(runs, ENDS[1] if end == ENDS[0] else ENDS[0])

    def test_changed_panel(self):
        old = self.real
        runs = join(old, fixture(old, 49152), 49152)
        arm = deepcopy(runs[7613, 7612, 2])
        arm[-1]["rows"][-1]["scores"]["fresh"]["native"]["cells"]["omitted"]["membership"]["n"] = 575
        with self.assertRaisesRegex(ValueError, "denominator"):
            draw({**runs, (7613, 7612, 2): arm}, 49152)
