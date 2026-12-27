"""Bound timing receipts to complete practice-order blocks."""

import unittest

from sss.suites.ascii_school.reader_substeps_order import blocks
from tools.residual.reader_substeps_order_cost import audit, capture, cost, name


class OrderClock(unittest.TestCase):
    def setUp(self):
        self.block = blocks()[0]
        self.pin = "a"*64
        self.log = ("2026-12-27T23:59:58.123456789Z\n"
                    f"Verified {name(self.block)} {self.pin} 365123456 2.5 3 1 0\n"
                    "2026-12-28T00:00:02.123456790Z\n")
        self.clock = capture(self.log, self.block)

    def test_overlap_charged_once(self):
        run = dict(design=dict(block=list(self.block)), sha256=self.pin,
                   archive=dict(sha256=self.pin, seconds=2.5, size=365123456),
                   rows=[dict(probe_s=.5, train_s=1)], setup_s=.125, boundary_s=0,
                   restore_s=0, split_s=.125, save_s=1, elapsed=3)
        self.assertEqual(self.clock["wall_ns"], 4000000001)
        self.assertEqual(cost(run, self.clock)[-2:], ("4.000", "24576.00"))
        for invalid in (dict(block=list(blocks()[1])), dict(bytes=0), dict(relay_s=3), dict(checkpoint="b"*64),
                        dict(wall_ns=2999999999), dict(private=True)):
            with self.subTest(invalid), self.assertRaises(ValueError):
                cost(run, dict(self.clock, **invalid))
        for invalid in (dict(save_s=2), dict(setup_s=float("nan"))):
            with self.assertRaises(ValueError):
                cost(dict(run, **invalid), self.clock)

    def test_log_errors(self):
        for raw in ("", self.log+self.log, self.log.replace("2026-12-28", "2026-12-26"),
                    self.log.replace(name(self.block), name(blocks()[1]))):
            with self.assertRaises(ValueError):
                capture(raw, self.block)

    def test_cohort_integrity_before_loading(self):
        next_clock = dict(self.clock, block=list(blocks()[1]))
        for rows in ([self.clock], [next_clock, self.clock], [self.clock, next_clock]):
            with self.assertRaisesRegex(ValueError, "Incomplete or repeated"):
                audit(rows)
