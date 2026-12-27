"""Check bounds against exact intersections of synthetic groups."""

from itertools import product
import unittest

from tools.residual.reader_substeps_lag_panels import EDITS, continuity, overlap, panel


def perfect(n):
    item = dict(pairs=n, both=n, flips=n)
    common = dict(families=n, total=6*n, complete=n, exact=6*n,
                  relevant={k: 3*v for k, v in item.items()}, nuisance=dict(pairs=2*n, both=2*n, flips=0))
    edits = {k: dict(both=n, flips=0 if k in ("order", "alternative") else n) for k in EDITS}
    q = dict(exact=n, strict=n, stop=n, common=common, edits=edits)
    return dict(stages=[q], membership=dict(n=n, strict=n), change=dict(retained=n, lost=0, gained=0))


class LagPanels(unittest.TestCase):
    def test_five_edit_intersections(self):
        # Each bit identifies a correct edit on an already correct original.
        observed = {}
        for a, b in product(range(32), repeat=2):
            pairs = tuple(((a >> i) & 1)+((b >> i) & 1) for i in range(5))
            strict = (a == 31)+(b == 31)
            mask = (1 << EDITS.index("key")) | (1 << EDITS.index("order"))
            three = (a & mask == mask)+(b & mask == mask)
            observed.setdefault((pairs, strict), set()).add(three)
        for (pairs, strict), hits in observed.items():
            self.assertEqual(overlap(3, 2, strict, dict(zip(EDITS, pairs))), (min(hits), max(hits)))

    def test_remaining_edits_constrain_three(self):
        pairs = dict.fromkeys(EDITS, 10)
        pairs.update(key=6, order=5)
        self.assertEqual(overlap(12, 10, 1, pairs), (1, 1))
        for bad in (0, 6, True):
            with self.assertRaises(ValueError):
                overlap(12, 10, bad, pairs)

    def test_all_three_reading_histories(self):
        # Each group passes neither, the three fixed-program views or all six.
        masks = list(product(range(3), repeat=2))
        for rows in product(masks, repeat=3):
            sizes = [sum(v > 0 for v in row) for row in rows]
            strict = [row.count(2) for row in rows]
            kept = [sum(x == y == 2 for x, y in zip(a, b)) for a, b in zip(rows, rows[1:])]
            continuous = sum(min(values) == 2 for values in zip(*rows))
            expected = sum(min(values) >= 1 for values in zip(*rows))
            for limits in ([(n, n) for n in sizes], [(s, 2) for s in strict]):
                lo, hi = continuity(2, limits, strict, kept, continuous)
                self.assertLessEqual(lo, expected)
                self.assertGreaterEqual(hi, expected)

    def test_first_fit_is_included_and_short_histories_are_unknown(self):
        cells = [perfect(12) for _ in range(4)]
        rows, bound = panel(cells, 12, 1, {"continuous": 12})
        self.assertEqual(bound, (12, 12))
        self.assertEqual(rows[0][7], "—")
        self.assertEqual(rows[1][7], "12")
        for start in (None, 2, 3):
            self.assertIsNone(panel(cells, 12, start, None)[1])
            with self.assertRaises(ValueError):
                panel(cells, 12, start, {"continuous": 12})
        with self.assertRaises(ValueError):
            panel(cells, 12, 1, None)

    def test_complete_cohort_with_no_fit(self):
        # Repeat a known low-fit historical score as a shape fixture, with no new evidence.
        import json
        from tools.residual.reader_substeps_lag_groups import ROOT, outcome
        from tools.residual.reader_substeps_lag_panels import FIRST, MILESTONES, SEEDS, STEP, summarize

        source = ROOT/"compare-7613-packet-staged-36864.json"
        scores = json.loads(source.read_bytes())["rows"][-1]["scores"]
        for point in scores.values():
            for cell in point["native"]["cells"].values():
                cell["change"] = dict(retained=cell["membership"]["strict"], lost=0, gained=0)
        for end in MILESTONES:
            runs, summaries = {}, {}
            for seed in SEEDS:
                steps = range(FIRST, end+1, STEP)
                runs[seed] = [dict(design=dict(seed=seed), sha256=f"{seed}-{s}",
                                   rows=[dict(step=s, scores=scores)]) for s in steps]
                lag = outcome(runs[seed])
                self.assertIsNone(lag["first_fit"])
                counts = {p+"/"+k: None for p in scores for k in ("familiar", "omitted")}
                summaries[seed] = dict(pins=[b["sha256"] for b in runs[seed]], lag=lag, counts=counts)
            tables = summarize(runs, summaries, end)
            self.assertEqual(len(tables["curves"].splitlines()), 2+18*len(steps))
            self.assertEqual(len(tables["continuous"].splitlines()), 2+18)
            self.assertIn("|7613|fresh|omitted|—|—|—|—|—|—|", tables["continuous"])
            with self.assertRaises(ValueError):
                summarize(runs, {}, end)
