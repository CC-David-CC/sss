import unittest

from sss.suites.ascii_school.reader_address import topology
from sss.suites.ascii_school.reader_recovery import fresh
from sss.suites.ascii_school.reader_retarget import ARMS, cases, panel


class Retarget(unittest.TestCase):
    def test_fresh_recombinations(self):
        practice, validation = fresh()
        seen = {topology(x.rows) for x in practice}
        seen.update(topology(x.rows) for g in validation for x in g.values())
        groups = panel()
        from sss.suites.ascii_school.structured_replication import fingerprint
        self.assertEqual(fingerprint(groups), "ff39ffdabb93b894387476a1593938860084c0438f7739957433ec2e3831b571")
        self.assertEqual(len(set(ARMS)), 16)
        self.assertEqual(len(groups), 48)
        for group in groups:
            keys = {topology(x.rows) for x in group.values()}
            self.assertTrue(keys.isdisjoint(seen))
            seen.update(keys)
        items = cases(groups)
        self.assertEqual(len(items), 768)
        for i, x in enumerate(items):
            other = items[i ^ 3]
            target = items[i ^ 2]
            self.assertEqual(target.query, x.query)
            self.assertEqual(target.rows, other.rows)
            self.assertNotIn(target.value, (x.value, other.value))
            self.assertEqual(target.value, items[i ^ 6].value)
            self.assertEqual(other.rows[x.support()][-1], target.value)
            self.assertNotEqual(x.support(), other.support())
