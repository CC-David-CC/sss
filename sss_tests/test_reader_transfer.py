import unittest
from collections import Counter

from sss.suites.ascii_school.reader_transfer import (
    CAUSAL, VARIANTS, controls, panel, parse, schedule, single,
)


class ReaderPanels(unittest.TestCase):
    def test_partitions_and_balance(self):
        practice = panel("practice")
        self.assertEqual(len(practice), 576)
        self.assertFalse(any(x in range(20, 26) for e in practice for x in e.tokens()))
        seen = {tuple(sorted(r[3] for r in e.rows)) for e in practice}
        for split in ("validation", "confirmation"):
            for novel in (False, True):
                groups = panel(split, novel)
                self.assertEqual(len(groups), 48 if novel else 192)
                self.assertEqual(controls(groups)["oracle"], len(groups))
                pairs = set()
                for k in VARIANTS:
                    values = Counter()
                    tokens = set()
                    for g in groups:
                        e = g[k]
                        self.assertEqual(parse(e.tokens()), e.value)
                        self.assertEqual(e.value != g["original"].value, k in CAUSAL)
                        self.assertEqual(single(e).rows[0][3], e.value)
                        values[e.query[0], e.support(), e.value, e.rows[0][2]] += 1
                        tokens.add(e.tokens())
                        pairs.add(tuple(sorted(r[3] for r in e.rows)))
                    self.assertEqual(len(tokens), len(groups))
                    self.assertEqual(set(values.values()), {2})
                self.assertTrue(pairs.isdisjoint(seen))
                seen.update(pairs)

    def test_bad_row_and_schedule(self):
        with self.assertRaises(ValueError):
            panel("practice", True)
        t = list(panel("practice")[0].tokens())
        t[2] = t[6]
        with self.assertRaises(ValueError):
            parse(t)
        order = schedule(7411, 1152)
        self.assertEqual(Counter(order), Counter({i: 16 for i in range(576)}))
        self.assertEqual(order[:768], schedule(7411, 96))
        self.assertNotEqual(order, schedule(7412, 1152))
