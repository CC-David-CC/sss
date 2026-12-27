from collections import Counter
import unittest

from sss.records import digest
from sss.suites.ascii_school.reader_substeps import SEEDS, batches
from sss.suites.ascii_school.reader_substeps_order import COMMON, SWITCH, grid, plan, windows
from tools.residual.reader_substeps_trajectories import cohort


class CompositionOrder(unittest.TestCase):
    def test_grid_and_windows(self):
        cells = grid()
        self.assertEqual(len(set(cells)), 15)
        self.assertEqual(len(cells), 15)
        self.assertEqual(cells[:3], tuple((s, s, 0) for s in SEEDS))
        self.assertEqual(sum(s == COMMON for _, s, _ in cells), 9)
        self.assertEqual(set(hi-lo for lo, hi in windows(49152)), {96, 192, 288})
        for args in ((7612, 7613, 0, 49152), (7612, 7612, True, 49152),
                     (7614, 7612, 3, 49152), (7613, 7613, 0, 61440)):
            with self.assertRaisesRegex(ValueError, "Unregistered"):
                plan(*args)

    def test_checkpoint_order_and_all_partial_epochs(self):
        parents = cohort("packet", "staged")
        for stream in SEEDS:
            base = batches(stream, "staged", 49152)
            self.assertEqual(plan(stream, stream, 0, 49152), base)
            for block in parents[stream]:
                steps = block["rows"][-1]["step"]
                self.assertEqual(digest(base[:steps]), block["design"]["order"])
            for phase in (1, 2):
                trial = plan(stream, stream, phase, 49152)
                self.assertEqual(trial[:SWITCH], base[:SWITCH])
                self.assertEqual(trial[:36864], plan(stream, stream, phase, 36864))
                for lo, hi in windows(49152):
                    self.assertEqual(Counter(trial[lo:hi]), Counter(base[lo:hi]))
                    self.assertTrue(all(t == "C" for t, _ in trial[lo:hi]))
                    k = lo+phase*((hi-lo)//3)
                    self.assertEqual(trial[lo:hi], base[k:hi]+base[lo:k])
                    self.assertNotEqual(trial[lo], base[lo])

    def test_initialization_does_not_change_common_stream(self):
        for phase in range(3):
            common = plan(COMMON, COMMON, phase, 49152)
            for init in SEEDS[1:]:
                self.assertEqual(plan(init, COMMON, phase, 49152), common)
