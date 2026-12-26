import unittest

from sss.records import digest
from sss.suites.ascii_school.reader_cache import SIZE, cases, generate, panel, topology
from sss.suites.ascii_school.structured_replication import fingerprint


class RenewalQueries(unittest.TestCase):
    def test_directions_payload_and_replay(self):
        groups = generate(set())
        self.assertEqual(fingerprint(groups), "476192cbaeb68173410e55142e959c8be4c909c66d933f623e532311bb319eea")
        items = cases(groups)
        self.assertEqual(len(items), 16*SIZE)
        self.assertEqual(digest([e.tokens() for e in items]), "b2dafb28ce6880416dc0ff9ca083d9e81f01d954715a5f65a2d4bbc24964b452")
        for i, current in enumerate(items):
            old, new = items[i ^ 3], items[i ^ 2]
            self.assertEqual(new.query, current.query)
            self.assertEqual(new.rows, old.rows)
            self.assertNotEqual(new.value, old.value)
            self.assertNotEqual(new.value, current.value)
            self.assertEqual(new.value, old.rows[current.support()][3])
            self.assertEqual(new.value, items[i ^ 6].value)
            self.assertNotEqual(new.support(), old.support())
        with self.assertRaises(ValueError):
            cases(groups[1:])
        with self.assertRaises(ValueError):
            panel(b"")

    def test_disjoint_redraw(self):
        data = generate(set())
        forbidden = {topology(x.rows) for x in data[0].values()}
        changed = generate(forbidden)
        self.assertTrue(forbidden.isdisjoint(topology(x.rows) for g in changed for x in g.values()))
