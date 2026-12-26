import unittest

from sss.suites.ascii_school.reader_erasure import SIZE, build, cases, panel, topology


class Erasure(unittest.TestCase):
    def test_disjoint_graphs_and_oracle(self):
        with self.assertRaises(ValueError):
            panel(b"")
        with self.assertRaises(ValueError):
            cases([])
        groups = build(set())
        seen = set()
        for group in groups:
            keys = {topology(x.rows) for x in group.values()}
            self.assertTrue(keys.isdisjoint(seen))
            seen.update(keys)
        items = cases(groups)
        self.assertEqual(len(items), SIZE*16)
        for i, x in enumerate(items):
            donor = items[i ^ 3]
            self.assertEqual(donor.query[1] != x.query[1], bool(i//8 % 2))
            self.assertNotEqual(donor.support(), x.support())
            self.assertEqual(donor.rows[x.support()][3], items[i ^ 2].value)
            self.assertNotEqual(donor.value, items[i ^ 2].value)
            self.assertEqual(items[i ^ 4].value, x.value)
