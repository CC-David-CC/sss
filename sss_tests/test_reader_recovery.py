import unittest
from collections import Counter

from sss.suites.ascii_school.reader_address import topology
from sss.suites.ascii_school.reader_recovery import fresh
from sss.suites.ascii_school.structured_teaching import RELEVANT, panels


class Panels(unittest.TestCase):
    def test_disjoint_and_balanced(self):
        old = {topology(x.rows) for data in panels().values() for g in data for x in g.values()}
        practice, test = fresh()
        self.assertEqual((len(practice), len(test)), (768, 48))
        for data in (practice, [g["original"] for g in test]):
            for key, n in ((lambda x: x.value, 12), (lambda x: x.query[1], 2), (lambda x: x.support(), 24)):
                counts = Counter(map(key, data))
                self.assertEqual(len(counts), n)
                self.assertEqual(set(counts.values()), {len(data)//n})
        seen = {topology(x.rows) for x in practice}
        self.assertEqual(len(seen), 768)
        self.assertTrue(seen.isdisjoint(old))
        seen.update(old)
        for group in test:
            self.assertEqual(len(group), 8)
            keys = {topology(x.rows) for x in group.values()}
            self.assertTrue(keys.isdisjoint(seen))
            seen.update(keys)
            for k, x in group.items():
                self.assertEqual(x.value != group["original"].value, k in RELEVANT)
