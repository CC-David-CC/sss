"""Check the complete continuation plan without loading any learned parameters."""

from collections import Counter
import unittest

from sss.suites.ascii_school.reader_substeps_order_retention import (
    BASE, EXTENSIONS, STEP, SWITCH, blocks, continued, grid, parent, plan, prefix, windows,
)


class RotationContinuation(unittest.TestCase):
    def test_no_histories_selected_or_repeated(self):
        order = blocks()
        self.assertEqual(len(set(order)), 24)
        for end in EXTENSIONS:
            self.assertEqual([b[:3] for b in order if b[3] == end], list(grid()[3:]))
        for i, b in enumerate(order):
            self.assertEqual(parent(*b), (*b[:3], BASE) if i < 12 else order[i-12])
        for b in ((7612, 7612, 0, 61440), (7612, 7613, 1, 61440), (7613, 7612, True, 61440),
                  (7614, 7612, 1, 49152), (7613, 7613, 2, 73728.0)):
            with self.assertRaises(ValueError):
                parent(*b)

    def test_partial_epoch_and_every_probe(self):
        lo, hi = next(windows(73728))
        self.assertEqual(lo, BASE)
        self.assertEqual(hi-lo, 288-(BASE-SWITCH) % 288)
        self.assertLess(hi-lo, 288)
        spans = list(windows(73728))
        self.assertEqual(spans[-1][1], 73728)
        self.assertTrue(all(a[1] == b[0] for a, b in zip(spans, spans[1:])))
        self.assertTrue(set(range(BASE+3072, 73729, 3072)) <= {b for _, b in spans})
        for start, stop in spans:
            self.assertEqual((start-SWITCH)//288, (stop-1-SWITCH)//288)
            self.assertTrue(stop % 3072 == 0 or (stop-SWITCH) % 288 == 0)

    def test_preserve_prefix_and_all_exposures(self):
        for init, stream, phase in grid():
            base = continued(stream, 73728)
            run = plan(init, stream, phase, 73728)
            self.assertEqual(run[:BASE], prefix(init, stream, phase, BASE))
            self.assertEqual(run[:BASE+STEP], plan(init, stream, phase, BASE+STEP))
            if not phase:
                self.assertEqual(run, base)
            for lo, hi in windows(73728):
                k = lo+phase*((hi-lo)//3)
                self.assertEqual(run[lo:hi], base[k:hi]+base[lo:k])
                self.assertEqual(Counter(run[lo:hi]), Counter(base[lo:hi]))
                self.assertTrue(all(task == "C" and len(ids) == 8 for task, ids in run[lo:hi]))

    def test_original_registration_remains_closed(self):
        with self.assertRaises(ValueError):
            prefix(7612, 7612, 1, 61440)
        with self.assertRaises(ValueError):
            plan(7614, 7612, 2, 86016)
        with self.assertRaises(ValueError):
            list(windows(49152))
