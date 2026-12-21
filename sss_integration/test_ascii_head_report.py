import math
import unittest

import torch

from sss.suites.ascii_school.attention import probes
from sss.suites.ascii_school.head_report import analyze, check_counts, check_passes
from sss_integration.ascii_heads import statistics
from tools.residual.head_selectivity import all_rows, relative


class AttentionReport(unittest.TestCase):
    def test_negative_control(self):
        p = torch.eye(6).view(1, 6, 1, 6).expand(1, 6, 8, 6)
        right = relative(p)
        wrong = relative(p.roll(2, -1))
        tied = relative(torch.full_like(p, 0.025))
        self.assertTrue((right["top"] == 1).all())
        self.assertTrue((wrong["advantage"] == -0.2).all())
        self.assertTrue((tied["top"] == 1 / 6).all())
        self.assertTrue((tied["advantage"].abs() < 1e-6).all())
        with self.assertRaises(ValueError):
            relative(2 * p)
        with self.assertRaises(ValueError):
            relative(p * 0)

    def test_preference(self):
        group = probes()[0]
        p = torch.ones(6, 8, 107) / 107
        out = all_rows(p, group)
        for kind in ("key", "value"):
            self.assertAlmostEqual(float(out[kind]["share"].mean()), 1 / 6)
            self.assertAlmostEqual(float(out[kind]["advantage"].mean()), 0)
        self.assertAlmostEqual(float(out["key"]["all"].mean()), 12 / 107)

    def test_entropy_and_direction(self):
        p = torch.full((1, 8, 12), 1 / 12)
        p[:, 0, 0] = 0.99989
        p[:, 0, 1:] = 0.00001
        logp = p.log()
        values = statistics(logp, logp[:, :, 1:4])
        self.assertAlmostEqual(float(values["entropy"][0, 1]), math.log(12), places=5)
        self.assertLess(values["entropy"][0, 0], 0.01)
        self.assertGreater(values["key_ce"][0, 0], 10)
        self.assertNotEqual(
            values["cross_entropy"][0, 0, 1], values["cross_entropy"][0, 1, 0]
        )
        stats = {k: v.tolist() for k, v in values.items()}
        check_passes(stats, 1)
        with self.assertRaises(ValueError):
            check_passes(stats, 2)
        stats["js"][0][0][0] = 0.2
        with self.assertRaises(ValueError):
            check_passes(stats, 1)
        with self.assertRaises(ValueError):
            analyze({})
        with self.assertRaises(ValueError):
            check_counts({"skills": {}}, {})
