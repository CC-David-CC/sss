from collections import Counter
import unittest

from sss.records import digest
from sss.suites.ascii_school.reader_address import CELLS, SEEDS, order, rotation, screen, tables, topology
from sss.suites.ascii_school.reader_compose import KEYS, SINGLE, training, views


class Address(unittest.TestCase):
    def test_matched_schedules(self):
        for i, seed in enumerate(SEEDS):
            self.assertEqual(rotation(seed), CELLS[i:]+CELLS[:i])
            ids = order(seed)
            self.assertEqual(len(ids), 18432)
            for j in range(0, len(ids), 1536):
                self.assertEqual(sorted(ids[j:j+1536]), list(range(1536)))
        with self.assertRaises(ValueError):
            order(7611)

    def test_fresh_families_and_contrasts(self):
        prior, data = screen(), tables()
        self.assertEqual(digest(data), "58bb0a025fe75021d199a81812b4c5082e13e19898c674bf7f52c04cdfeaec67")
        seen = {topology(t) for family in prior.values() for t, _ in family}
        self.assertEqual(len(training(data, True)), 1536)
        self.assertEqual(len(data["validation"]), 48)
        for family in data.values():
            for pair in family:
                pin = topology(pair[0])
                self.assertNotIn(pin, seen)
                seen.add(pin)
                self.assertEqual(pin, topology(pair[1]))
                groups = [views(pair, k, op) for op in SINGLE for k in KEYS]
                for name in groups[0]:
                    self.assertEqual(Counter(g[name].answer() for g in groups),
                                     Counter({14+k: 2 for k in KEYS}))
                    for g in groups:
                        self.assertEqual(g[name].answer() == g["original"].answer(),
                                         name in ("original", "order", "alternative"))
