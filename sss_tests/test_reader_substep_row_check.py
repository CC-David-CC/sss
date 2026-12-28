"""Structural tests only. These do not score a newly trained model."""

import json
from pathlib import Path
import unittest

from sss.suites.ascii_school.reader_substeps_row_order import ENDS, STEP, manifest
from tools.residual.reader_substeps_row_check import check_presentation, schedule, verify


class RowEvidence(unittest.TestCase):
    def test_all_paired_blocks(self):
        jobs = list(schedule())
        self.assertEqual(len(set(jobs)), 24)
        for i in range(0, 24, 2):
            a, b = jobs[i:i+2]
            self.assertEqual(a[::2], b[::2])
            self.assertEqual({a[1], b[1]}, {"fixed", "varying"})
            self.assertEqual(a[2], ENDS[i//6])
            if i >= 6:
                self.assertNotEqual(a[1], jobs[i-6][1])

    def test_layout_branch_binding(self):
        seed = 7613
        for arm, other in (("fixed", "varying"), ("varying", "fixed")):
            prior = {}
            for end in ENDS:
                current = manifest(seed, arm, end)
                cfg = dict(seed=seed, start=end-STEP, tokens=9830400,
                           composition=current["practice"], presentation=current)
                check_presentation(cfg, prior, arm)
                for field in ("first", "last", "layouts", "batches", "protocol"):
                    with self.assertRaises(ValueError):
                        check_presentation(dict(cfg, presentation=dict(current, **{field: "changed"})),
                                           prior, arm)
                with self.assertRaises(ValueError):
                    check_presentation(cfg, prior, other)
                with self.assertRaises(ValueError):
                    check_presentation(cfg, dict(presentation=manifest(seed, other, max(ENDS[0], end-STEP))), arm)
                prior = cfg

    def test_reject_unmodified_continuation(self):
        root = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/substeps"
        prior = json.loads((root/"lag-7612-147456.json").read_bytes())
        run = json.loads((root/"longer-7612-159744.json").read_bytes())
        for arm in ("original", "fixed", "varying"):
            with self.assertRaises(ValueError):
                verify(run, prior, arm)
