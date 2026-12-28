"""Score tiny labeled outcomes by identity, then discard identities and check every bound."""

from itertools import product
import json
import unittest

from sss.suites.ascii_school.reader_substeps import panels
from tools.residual.reader_substeps_lag_groups import ROOT
from tools.residual.reader_row_familiar import bounds, measure, reversals, two


def outcome(mask, reorder, alt=1):
    """Two starts per program, with independent correctness on original and reordered rows."""
    hits = {i for i in range(8) if mask >> i & 1}
    familiar = {0, 1, 2, 3, 6, 7}
    known = hits & familiar
    other = hits - familiar
    order = {k for i, k in enumerate(sorted(familiar)) if reorder >> i & 1}
    # Flip the first or second instruction bit. The alternative also permutes keys.
    toggles = (4, 4 ^ alt, 2)

    def edits(rows):
        return [sum((i ^ change) in hits for i in rows) for change in toggles]

    within = {i for i in known & order if i ^ 1 in known}
    clean = {i for i in within if {i ^ v for v in toggles} & familiar <= known}
    strict = {i for i in within if {i ^ v for v in toggles} <= hits}
    params = (2, len(known), sum((i ^ 1) in hits for i in known), len(known & order),
              len(strict), len(other), edits(known), edits(other))
    return params, clean, strict


class Familiar(unittest.TestCase):
    def contains(self, row, name, n):
        self.assertLessEqual(row[name+"_min"], n)
        self.assertLessEqual(n, row[name+"_max"])

    def test_every_response_pattern(self):
        for args in product(range(256), range(64), (0, 1)):
            inputs, clean, strict = outcome(*args)
            result = bounds(*inputs)
            self.contains(result, "familiar", len(clean))
            self.contains(result, "ba_only", len(clean-strict))

    def test_change_across_two_checks(self):
        # Different error sets, holding the alternative-key mapping fixed.
        rows = [outcome(i, 63 if i % 3 else i % 64) for i in range(256)]
        observations = [(bounds(*params), clean, strict) for params, clean, strict in rows]
        for (a, fa, sa), (b, fb, sb) in product(observations, repeat=2):
            changes = dict(retained=len(sa & sb), gained=len(sb-sa), lost=len(sa-sb))
            summary = two(a, b, changes)
            self.contains(summary, "familiar_both", len(fa & fb))
            self.contains(summary, "ba_only_both", len((fa-sa) & (fb-sb)))
            self.contains(summary, "ab_strict_kept", len(sa & sb & {2, 3}))

    def test_controls(self):
        # All requests pass, only BA fails, then every request fails.
        for mask, correct, strict in [(255, 6, 6), (207, 6, 2), (0, 0, 0)]:
            params, _, _ = outcome(mask, 63)
            row = bounds(*params)
            self.assertEqual(row["familiar_min"], correct)
            self.assertEqual(row["familiar_max"], correct)
            self.assertEqual(row["strict"], strict)
            self.assertEqual(row["ba_only_min"], correct-strict)
            self.assertEqual(row["ba_only_max"], correct-strict)

    def test_corrupt_counts(self):
        original = outcome(207, 63)[0]
        for i, value in [(0, 0), (1, True), (2, 5), (3, -1), (4, 3), (5, 3),
                         (6, [3, 4, 4]), (7, [1, 0, 0]), (7, [0, 0])]:
            args = list(original)
            args[i] = value
            with self.assertRaises(ValueError):
                bounds(*args)
        row = bounds(*original)
        for change in [dict(retained=1, gained=0, lost=0), dict(retained=True, gained=1, lost=1)]:
            with self.assertRaises(ValueError):
                two(row, row, change)

    def test_registered_table(self):
        self.assertEqual(reversals(panels()["fresh"][:1]), 12)
        data = json.loads((ROOT/"rows-7614-varying-221184.json").read_bytes())
        item = data["rows"][-1]["scores"]["fresh"]
        row = measure(item, "fresh", 576)
        self.assertEqual((row["original"], row["order"], row["strict"]), (1721, 1714, 572))
        self.assertEqual((row["ba_only_min"], row["ba_only_max"]), (1124, 1142))
        item["native"]["cells"]["familiar"]["controls"]["solver"]["strict"] -= 1
        with self.assertRaises(ValueError):
            measure(item, "fresh", 576)
