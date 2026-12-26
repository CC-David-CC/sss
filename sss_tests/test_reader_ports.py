from collections import Counter
import unittest

from sss.suites.ascii_school.reader_ports import SEEDS, alphabet, controls, panels, parse, practice, schedule
from sss.suites.ascii_school.reader_transfer import VARIANTS


class Ports(unittest.TestCase):
    def test_paired_exposure(self):
        for seed in (7510, *SEEDS):
            bank, grounded = practice(seed, "grounded")
            repeated, control = practice(seed, "control")
            symbols = alphabet(seed)
            self.assertEqual(bank, repeated)
            self.assertEqual(len(set(bank)), 576)
            self.assertEqual(grounded[:96], control[:96])
            for calls, expected in ((grounded, [8]*12+[16]*6), (control, [16]*12+[0]*6)):
                self.assertEqual(len(calls), 192)
                counts = Counter((parse(e.tokens()), e.query[0], e.rows[0][2]) for e in calls)
                for symbol, n in zip(symbols, expected, strict=True):
                    for side in (0, 1):
                        for name in (3, 4):
                            self.assertEqual(counts[symbol, side, name], n//4)
            order = schedule(seed)
            self.assertEqual(order[:96], schedule(seed, 1))
            self.assertEqual(len(order), 2304)
            self.assertEqual([s for s, _ in order], [0, 0, 0, 1]*576)
            for start in range(0, len(order), 96):
                for source, n in enumerate((576, 192)):
                    ids = sorted(i for s, batch in order[start:start+96] if s == source for i in batch)
                    self.assertEqual(ids, list(range(n)))

    def test_disjoint_edits(self):
        with self.assertRaises(ValueError):
            panels(7510, "confirmation")
        for seed in SEEDS:
            bank, _ = practice(seed, "grounded")
            seen = {e.tokens() for e in bank}
            for split in ("validation", "confirmation"):
                for name, groups in panels(seed, split).items():
                    n = 192 if name == "base" else 48
                    self.assertEqual(len(groups), n)
                    self.assertEqual(controls(groups)["oracle"], n)
                    inputs = set()
                    for k in VARIANTS:
                        items = [g[k].tokens() for g in groups]
                        self.assertEqual(len(set(items)), n)
                        self.assertEqual(set(Counter(map(parse, items)).values()), {16})
                        inputs.update(items)
                    self.assertTrue(inputs.isdisjoint(seen))
                    seen.update(inputs)
            bad = list(bank[0].tokens())
            bad[5] = bad[9]
            with self.assertRaises(ValueError):
                parse(bad)
