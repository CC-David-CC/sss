import unittest

from sss.suites.ascii_school.reader_substeps import SEEDS, batches
from sss.suites.ascii_school.reader_substeps_long import ANCHORS, FIELD_STEPS, field_plan
from tools.residual.reader_substeps_p4 import load


class FieldOrder(unittest.TestCase):
    def test_anchors_and_complete_permutations(self):
        self.assertEqual(ANCHORS, {s: blocks[-1]["sha256"] for s, blocks in load().items()})
        self.assertEqual(tuple(FIELD_STEPS), tuple(range(12288, 49152, 3072)))
        self.assertEqual(tuple(v[0] for v in FIELD_STEPS.values()), tuple(range(15360, 49153, 3072)))
        for seed in SEEDS:
            plan = field_plan(seed)
            self.assertEqual(plan[:24576], batches(seed, "staged", 24576))
            self.assertTrue(all(k == "F" and len(ids) == 8 for k, ids in plan[12288:]))
            self.assertEqual(len(plan), 49152)
            for i in range(12288, 49152, 576):
                self.assertEqual(sorted(v for _, group in plan[i:i+576] for v in group), list(range(4608)))
