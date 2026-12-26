from random import Random
import unittest

from sss.suites.ascii_school.reader_ba_long import ARMS, BLOCKS, SEEDS, indices, schedule
from sss.suites.ascii_school.reader_ordered import order
from tools.residual.reader_ordered import schedule as original


class Locked(unittest.TestCase):
    def test_cohort(self):
        self.assertEqual(schedule(), original(8))
        self.assertEqual(set(schedule()), {(s, a) for s in SEEDS for a in ARMS})
        self.assertEqual(len(set(schedule())), 24)
        self.assertEqual([b[-1] for b in BLOCKS.values()], [12288, 24576, 36864, 49152])
        for start, probes in BLOCKS.items():
            self.assertEqual((start, *probes), tuple(sorted({start, *probes})))
        for args in ((7611, 12288), (7612, 12287)):
            with self.assertRaises(ValueError):
                indices(*args)

    def test_partial_epochs(self):
        for seed in SEEDS:
            rng = Random(seed)
            draws = [i for _ in range(171) for i in rng.sample(range(2304), 2304)]
            self.assertEqual(draws[:18432], order(seed))
            for stop in (*BLOCKS, 49152):
                self.assertEqual(indices(seed, stop), draws[:8*stop])
