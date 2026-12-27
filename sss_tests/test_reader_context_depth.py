from collections import Counter
import unittest

from sss.suites.ascii_school.reader_address import order as baseline
from sss.suites.ascii_school.reader_context import SEEDS, order
from sss.suites.ascii_school.reader_context_depth import CELLS, END, inputs, intermediate, schedule


class DepthStreams(unittest.TestCase):
    def test_equivalent_budgets(self):
        for seed in SEEDS:
            grouped = schedule(seed, "grouped-single")
            mixed = schedule(seed, "mixed-single")
            self.assertEqual(grouped[:2304], order(seed, 2304))
            self.assertEqual([i for batch in mixed[:2304] for i in batch], baseline(seed))
            self.assertEqual(len(grouped), END)
            self.assertEqual(len(mixed), END)
            for cell in CELLS:
                self.assertEqual(schedule(seed, cell), grouped if cell.startswith("grouped") else mixed)
            for i in range(0, END, 384):
                for stream in (mixed, grouped):
                    counts = Counter(t for b in stream[i:i+384] for t in b)
                    self.assertEqual(counts, {t: 2 for t in range(1536)})
        with self.assertRaises(ValueError):
            schedule(SEEDS[0], "mixed-invalid")

    def test_fresh(self):
        practice, fresh, probes, _ = inputs()
        self.assertEqual(len(set(fresh)), 1152)
        self.assertFalse(set(practice).intersection(fresh))
        self.assertTrue(set(probes["none"]) < set(fresh))
        wider = {**probes, **intermediate(probes)}
        for n in range(1, 8):
            x, y = (wider[f"{kind}{n}"] for kind in ("related", "unrelated"))
            self.assertEqual(x[n::n+1], probes["none"])
            self.assertEqual(y[n::n+1], probes["none"])
            self.assertEqual([r.answer() for r in x], [r.answer() for r in y])
            for i in range(96):
                self.assertEqual(x[i*(n+1):i*(n+1)+n], probes["related7"][8*i:8*i+n])
