import unittest

from sss.suites.ascii_school.structured_schedule import BLOCK, BLOCKS, STEPS, indices, stream, unpack
from sss.suites.ascii_school.structured_teaching import panels


class Schedule(unittest.TestCase):
    def test_round_trip_and_prefix(self):
        data = stream()
        for row in panels(24, 0)["practice"]:
            self.assertEqual(unpack(next(data)), row["original"])
        with self.assertRaises(ValueError):
            unpack(next(data)[:-1])

    def test_new_vs_replay(self):
        old, new = (indices(7311, mode) for mode in (False, True))
        self.assertEqual(old[:BLOCK], new[:BLOCK])
        self.assertNotEqual(old[:BLOCK], old[BLOCK:2*BLOCK])
        self.assertEqual(len(set(old)), BLOCK)
        self.assertEqual(len(set(new)), BLOCK*BLOCKS)
        self.assertEqual(len(new), STEPS[-1]*8)
        self.assertEqual([i % BLOCK for i in new], old)
