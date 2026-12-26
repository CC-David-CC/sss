import unittest

from sss.suites.ascii_school.reader_address import topology
from sss.suites.ascii_school.reader_chain import calls
from sss.suites.ascii_school.structured_rebinding_transfer import exclusions, transfer
from sss.suites.ascii_school.structured_teaching import NUISANCE, RELEVANT


class FreshTransfer(unittest.TestCase):
    def test_no_shared_graph_or_changed_grader(self):
        groups = transfer()
        from sss.suites.ascii_school.structured_replication import fingerprint
        self.assertEqual(fingerprint(groups), "5297f7842d396c23c6673fa6c370a525bf5c0c25f8a031a54ef98785d3512315")
        self.assertEqual(len(groups), 96)
        seen = exclusions()
        for g in groups:
            self.assertEqual(set(g), {"original", *RELEVANT, *NUISANCE})
            keys = {topology(x.rows) for x in g.values()}
            self.assertTrue(keys.isdisjoint(seen))
            seen.update(keys)
            for k, x in g.items():
                self.assertEqual(x.value != g["original"].value, k in RELEVANT)
                self.assertEqual(x.value, x.rows[x.support()][3])
        for block in (groups[:48], groups[48:]):
            items = calls(block)
            self.assertEqual(len(items), 2304)
            for (i, order, relation, key), x in items.items():
                self.assertEqual(x.rows, block[i]["order" if order else "original"].rows)
                self.assertEqual(x.query, (key, 12+relation))
                self.assertEqual(x.value, x.rows[x.support()][3])
