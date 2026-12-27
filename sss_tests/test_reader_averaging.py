import unittest

from sss.records import digest
from sss.suites.ascii_school.reader_address import topology
from sss.suites.ascii_school.reader_averaging import STEPS, WIDTH, draws, variants
from sss.suites.ascii_school.reader_compose import KEYS, OMIT, Request
from sss.suites.ascii_school.structured_teaching import PAYLOAD


class TrainingViews(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.views = draws(7612)

    def test_equivalent_paths_and_contrasts(self):
        a, b, c = self.views
        self.assertEqual(len(set(a)), STEPS * WIDTH)
        for original, shuffled, renamed in zip(a, b, c, strict=True):
            self.assertNotEqual(original.ops, OMIT)
            self.assertEqual(original.ops, shuffled.ops)
            self.assertEqual(original.ops, renamed.ops)
            self.assertEqual(sorted(original.table), sorted(shuffled.table))
            self.assertNotEqual(original.table, shuffled.table)
            self.assertEqual(original.answer(), shuffled.answer())
            remap = {left[0]: right[0] for left, right in zip(original.table, renamed.table, strict=True)}
            self.assertEqual(topology(original.table), topology(renamed.table))
            self.assertEqual(renamed.key, remap[original.key])
            self.assertEqual(renamed.answer(), PAYLOAD+remap[original.answer()-PAYLOAD])
            different = Request(original.table, (original.key+1) % 12, original.ops)
            self.assertNotEqual(original.answer(), different.answer())

    def test_seed_and_order(self):
        def pin(views):
            return digest([[r.inputs() for r in view] for view in views])
        self.assertEqual(pin(draws(7612)), pin(self.views))
        self.assertNotEqual(pin(draws(7613)), pin(self.views))
        with self.assertRaises(ValueError):
            draws(-1)

    def test_invalid_transform(self):
        row, other, _ = (v[0].table for v in self.views)
        for mapping in (KEYS, [0]*12, KEYS[:-1]):
            with self.assertRaises(ValueError):
                variants((row, other), mapping)
        with self.assertRaises(ValueError):
            variants((row, row), KEYS[1:]+KEYS[:1])
