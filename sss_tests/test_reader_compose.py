from collections import Counter
import unittest

from sss.suites.ascii_school.reader_compose import (
    KEYS, OMIT, PROGRAMS, SINGLE, schedule, shortcuts, tables, training, views,
)


class Compose(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = tables()

    def test_omitted_and_balanced(self):
        canonical = {table for table, _ in self.data["validation"]}
        for single, epochs in ((False, 2), (True, 3)):
            ids = schedule(single)
            self.assertEqual(len(ids), 576*8)
            for omitted in PROGRAMS:
                bank = training(self.data, single, omitted)
                self.assertEqual(set(Counter(ids).values()), {epochs})
                self.assertEqual(set(ids), set(range(len(bank))))
                self.assertTrue(all(r.ops != omitted and r.table not in canonical for r in bank))
                self.assertEqual(len({r.inputs() for r in bank}), len(bank))
                self.assertTrue(all(len(r.inputs()[0]) == 99 for r in bank))
                self.assertEqual(set(Counter(r.answer() for r in bank).values()), {len(bank)//12})

    def test_two_executors_and_edits(self):
        repeats = 0
        for table in self.data["validation"]:
            for ops in SINGLE+PROGRAMS:
                groups = [views(table, k, ops) for k in KEYS]
                for name in groups[0]:
                    self.assertEqual(len({g[name].answer() for g in groups}), 12)
                for group in groups:
                    r = group["original"]
                    s = shortcuts(r)
                    self.assertEqual(s["solver"], r.answer())
                    if len(set(ops)) == 1:
                        self.assertEqual(s["reversed"], s["solver"])
                    if ops == OMIT:
                        self.assertEqual(s["reversed"], s["fixed"])
                    repeats += len(set(r.trace())) < len(ops)
        self.assertGreater(repeats, 0)
