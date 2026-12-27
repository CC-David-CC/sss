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


class RegisteredBlocks(unittest.TestCase):
    def test_original_pins_and_all_edges(self):
        from sss.suites.ascii_school.reader_substeps_order import FIELD_PINS, INITIAL, blocks, parent

        original = cohort("packet", "staged", SWITCH)
        for seed in SEEDS:
            field = original[seed][-1]
            self.assertEqual(FIELD_PINS[seed], field["sha256"])
            self.assertEqual(INITIAL[seed], field["design"]["initial"])
        cells = blocks()
        self.assertEqual(len(cells), 28)
        self.assertEqual(len(set(cells)), 28)
        self.assertEqual([c[-1] for c in cells], [12288]*2+[24576]*2+[36864]*12+[49152]*12)
        seen = {}
        for cell in cells:
            init, stream, phase, end = cell
            prev = parent(*cell)
            if prev is None:
                self.assertNotEqual(init, stream)
                self.assertEqual((stream, phase, end), (7612, 0, 12288))
            elif isinstance(prev, str):
                self.assertEqual((stream, end, prev), (init, 36864, FIELD_PINS[init]))
            else:
                self.assertIn(prev, seen)
                self.assertEqual(prev[:2], (init, stream))
                self.assertEqual(prev[2], phase if end == 49152 else 0)
                self.assertEqual(prev[3]+12288, end)
            seen[cell] = prev
        for seed in SEEDS[1:]:
            self.assertEqual({seen[seed, COMMON, p, 36864] for p in range(3)}, {(seed, COMMON, 0, 24576)})

    def test_prefixes_and_no_historical_retraining(self):
        from sss.suites.ascii_school.reader_substeps_order import block_plan

        for seed in SEEDS[1:]:
            prefix = block_plan(seed, COMMON, 0, 24576)
            self.assertEqual(prefix, batches(COMMON, "staged", 24576))
            self.assertEqual(prefix[:12288], block_plan(seed, COMMON, 0, 12288))
            for phase in range(3):
                self.assertEqual(block_plan(seed, COMMON, phase, 36864)[:24576], prefix)
        for bad in ((7612, 7612, 0, 36864), (7613, 7613, 0, 49152), (7614, 7614, 0, 24576),
                    (7614, 7612, 1, 12288), (7613, 7612, True, 49152), (7613, 7612, 2, 61440)):
            with self.assertRaisesRegex(ValueError, "registered"):
                block_plan(*bad)
