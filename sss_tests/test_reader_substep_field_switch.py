import unittest

from sss.suites.ascii_school.reader_substeps import SEEDS, batches
from sss.suites.ascii_school.reader_substeps_field_switch import FORKS, plan, readings, waves
from sss.suites.ascii_school.reader_substeps_long import field_plan


class FieldSwitch(unittest.TestCase):
    def test_census_and_alternation(self):
        work = waves()
        self.assertEqual(len(work), 24)
        self.assertEqual(len(set(work)), 24)
        for fork in FORKS:
            self.assertEqual([i for f, i in work if f == fork], list(range(fork, 73728, 3072)))
        for i in range(8):
            pair = work[2*i:2*i+2]
            self.assertEqual(tuple(f for f, _ in pair), FORKS if i % 2 == 0 else FORKS[::-1])
            self.assertEqual([start-f for f, start in pair], [i*3072]*2)
        self.assertTrue(all(f == 24576 for f, _ in work[16:]))

    def test_every_example_and_both_anchors(self):
        for seed in SEEDS:
            early, late = (plan(seed, f) for f in FORKS)
            self.assertEqual((len(early), len(late)), (73728, 73728))
            self.assertEqual(early[:49152], batches(seed, "staged", 49152))
            self.assertEqual(late[:49152], field_plan(seed))
            self.assertEqual(early[24576:49152], late[49152:])
            self.assertEqual(early[24576:], batches(seed, "direct", 49152))

    def test_contrasts_not_interchangeable(self):
        self.assertEqual(readings(24576, "composition"), (36864, 49152))
        for f in FORKS:
            self.assertEqual(readings(f, "total"), (61440, 73728))
        self.assertEqual(readings(49152, "composition"), (61440, 73728))
        for args in ((7615, 24576), (7612, 36864)):
            with self.assertRaises(ValueError):
                plan(*args)
        with self.assertRaises(ValueError):
            readings(24576, "selected")
