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

    def test_exact_whole_field_checkpoint_pins(self):
        import json
        from sss.suites.ascii_school.reader_substeps_field_switch import PINS, check_parent
        from tools.residual.reader_substeps_long import ROOT

        for fork in FORKS:
            rows = (ROOT/f"p4-{fork}.jsonl").read_bytes().splitlines()
            self.assertEqual(len(rows), 3)
            for seed, line in zip(SEEDS, rows, strict=True):
                record = json.loads(line)
                self.assertEqual(record["archive"]["sha256"], PINS[fork][seed])
                check_parent(record, fork, fork, seed)
                record["sha256"] = PINS[fork][7613 if seed == 7612 else 7612]
                with self.assertRaisesRegex(ValueError, "checkpoint"):
                    check_parent(record, fork, fork, seed)
                for start in (fork-3072, fork+1, 73728):
                    with self.assertRaisesRegex(ValueError, "Unregistered"):
                        check_parent(record, fork, start, seed)

    def test_overlapping_clock_does_not_allow_parent_swap(self):
        from sss.suites.ascii_school.reader_substeps_field_switch import PINS, check_parent
        from sss.suites.ascii_school.reader_substeps_long import ANCHORS

        for fork, wrong in ((24576, 49152), (49152, 24576)):
            parent = dict(design=dict(schedule="p4_compose", fork=fork, start=49152, mini=False, seed=7612,
                                      anchor=ANCHORS[7612], field_parent=PINS[fork][7612]),
                          rows=[dict(step=52224)])
            check_parent(parent, fork, 52224, 7612)
            with self.assertRaisesRegex(ValueError, "Crossed"):
                check_parent(parent, wrong, 52224, 7612)
            parent["design"]["field_parent"] = PINS[wrong][7612]
            with self.assertRaisesRegex(ValueError, "Crossed"):
                check_parent(parent, fork, 52224, 7612)
