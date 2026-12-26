import unittest

from sss.suites.ascii_school.reader_stream import (
    SIZE, START, episodes, generate_tables, inputs, panel, topology,
)


class RequestHistories(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups = generate_tables(set())
        cls.data = episodes(cls.groups)

    def test_repeated_changes(self):
        for i, (group, ep) in enumerate(zip(self.groups, self.data, strict=True), START):
            self.assertEqual((len(ep), len(ep[0])), (17, 8))
            self.assertEqual(ep[0][0], group["original"])
            for lane in zip(*ep, strict=True):
                self.assertEqual(len({e.query for e in lane}), 11)
                self.assertEqual(len({e.rows for e in lane}), 1)
                for j, item in enumerate(lane):
                    self.assertEqual(item.rows[item.support()][3], item.value)
                    if j:
                        self.assertNotEqual(lane[j-1].value, item.value)
                for block in range(4):
                    x, y, c, back = lane[1+4*block:5+4*block]
                    self.assertEqual(back, lane[0])
                    self.assertEqual(c.query, group[("key", "relation")[(i+block) % 2]].query)
                    self.assertEqual(x.query[1], y.query[1])
                    self.assertEqual(y.query[1], c.query[1])

    def test_changed_history_and_payload(self):
        for ep in self.data:
            for j, row in enumerate(ep):
                for i, e in enumerate(row):
                    self.assertEqual(e, ep[j+{1: 1, 2: -1}.get(j % 4, 0)][i ^ 1])
                    self.assertEqual(e.query, row[i ^ 2].query)
                    self.assertNotEqual(e.value, row[i ^ 2].value)
                    self.assertEqual(e.value, row[i ^ 4].value)
                    self.assertEqual(sorted(e.rows), sorted(row[i ^ 4].rows))
                    self.assertNotEqual(e.rows, row[i ^ 4].rows)

    def test_disjoint_replay(self):
        self.assertEqual(len(self.groups), SIZE)
        self.assertEqual(inputs(self.groups), inputs(generate_tables(set())))
        reserved = {topology(e.rows) for e in self.groups[0].values()}
        fresh = generate_tables(reserved)
        self.assertTrue(reserved.isdisjoint(topology(e.rows) for g in fresh for e in g.values()))
        with self.assertRaises(ValueError):
            episodes(self.groups[:-1])
        with self.assertRaises(ValueError):
            panel(b"")
