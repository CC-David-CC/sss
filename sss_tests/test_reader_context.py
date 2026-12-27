from collections import Counter
import unittest

from sss.records import digest
from sss.suites.ascii_school.reader_context import DEPTHS, SEEDS, order, problem
from sss.suites.ascii_school.reader_address import topology


class ContextCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.practice, cls.probes, cls.pins = problem()

    def test_topology_and_pin(self):
        self.assertEqual(digest(self.pins), "284fa70d0cce4a98911ac0cf1508e51a138915392c788aef1023c9e38d2b42c1")
        practice = {topology(r.table) for r in self.practice}
        target = {topology(r.table) for r in self.probes["none"]}
        self.assertEqual((len(practice), len(target)), (64, 48))
        self.assertFalse(practice & target)

    def test_stream_prefix_and_balance(self):
        pins = set()
        for seed in SEEDS:
            stream = order(seed, 2304)
            self.assertEqual(order(seed, 288), stream[:288])
            pins.add(digest(stream))
            for start in range(0, len(stream), 384):
                counts = Counter()
                for batch in stream[start:start+384]:
                    self.assertEqual(len(set(batch)), 8)
                    self.assertEqual(len({i//12 for i in batch}), 1)
                    counts.update(batch)
                self.assertEqual(counts, {i: 2 for i in range(1536)})
        self.assertEqual(len(pins), 3)
        for seed, end in ((1, 96), (7612, 0), (7612, 42)):
            with self.assertRaises(ValueError):
                order(seed, end)

    def test_pairs_and_demo_exclusion(self):
        p = self.probes
        held = set(p["none"]+p["key"]+p["order"])
        for j, r in enumerate(p["none"]):
            self.assertEqual(r.answer(), p["order"][j].answer())
            self.assertNotEqual(r.answer(), p["key"][j].answer())
            for n in DEPTHS:
                lo = j*(n+1)
                x, y = (p[f"{kind}{n}"][lo:lo+n+1] for kind in ("related", "unrelated"))
                self.assertEqual(x[-1], r)
                self.assertEqual(y[-1], r)
                self.assertEqual([t.answer() for t in x], [t.answer() for t in y])
                self.assertEqual(len({t.answer() for t in x}), n+1)
                self.assertFalse(held.intersection(x[:-1]+y[:-1]))
                self.assertEqual(x[:-1], p["related7"][8*j:8*j+n])
                self.assertTrue(all(t.table == r.table for t in x))
                self.assertTrue(all(t.table != r.table for t in y[:-1]))
