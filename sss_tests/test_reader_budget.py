import unittest

from sss.suites.ascii_school.reader_budget import allocations, candidates, cases, check_stream, panels, select, topology


class Budget(unittest.TestCase):
    def test_slots_and_ties(self):
        blocks = list(allocations(1536))
        self.assertEqual(sorted(i for block in blocks for i in block), list(range(1536)))
        tied = select([1]*1536)
        relation = select([(i//8) % 2 for i in range(1536)])
        for block in blocks:
            self.assertEqual(sum(tied[i] for i in block), 1)
            self.assertEqual(tied[block[0]], 1)
            self.assertEqual(len({i % 8 for i in block}), 1)
            self.assertEqual({i//8 % 4 for i in block}, set(range(4)))
            self.assertEqual(sum(relation[i] for i in block if i//8 % 2), 1)
        with self.assertRaises(ValueError):
            select([0]*31)
        with self.assertRaises(ValueError):
            check_stream({}, b"")
        with self.assertRaises(ValueError):
            panels(b"")

    def test_independent_and_aligned(self):
        seen = set()
        for name, groups in candidates(set()).items():
            items = cases(groups, name)
            self.assertEqual(len(items), 16*len(groups))
            for group in groups:
                keys = {topology(x.rows) for x in group.values()}
                self.assertTrue(seen.isdisjoint(keys))
                seen.update(keys)
            for i, e in enumerate(items):
                stale = items[i ^ 3]
                self.assertEqual(e.query[1] != stale.query[1], bool(i//8 % 2))
                self.assertEqual(stale.rows[e.support()][3], items[i ^ 2].value)
                self.assertNotEqual(e.support(), stale.support())
