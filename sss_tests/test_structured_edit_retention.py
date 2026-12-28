"""Compare aggregate bounds to exhaustive response and membership examples."""

from collections import defaultdict
from itertools import product
import unittest

from tools.residual.structured_edit_retention import changes, overlap, report


class EditRetention(unittest.TestCase):
    def test_all_response_pairs(self):
        # Distinct codes denote whole responses. 2 and 3 are wrong for both views.
        for relevant in (False, True):
            possible = defaultdict(set)
            for values in product(range(4), repeat=6):
                pairs = list(zip(values[::2], values[1::2], strict=True))
                original = sum(a == 0 for a, b in pairs)
                correct = sum(b == int(relevant) for a, b in pairs)
                both = sum(a == 0 and b == int(relevant) for a, b in pairs)
                flips = sum(a != b for a, b in pairs)
                wrong = sum(a != b and a != 0 and b != int(relevant) for a, b in pairs)
                possible[original, correct, both, flips].add(wrong)
            for key in product(range(4), repeat=4):
                original, correct, both, flips = key
                edit = dict(correct=correct, both=both, flips=flips)
                if key not in possible:
                    with self.assertRaises(ValueError):
                        changes(3, original, edit, relevant)
                    continue
                part = changes(3, original, edit, relevant)
                self.assertEqual(set(range(part["wrong_min"], part["wrong_max"]+1)), possible[key])
                self.assertEqual(sum(part[k] for k in ("original_only", "edit_only", "both", "neither")), 3)

    def test_all_adjacent_memberships(self):
        # At each reading 0 misses the original, 1 gets it alone, 2 gets both.
        possible = defaultdict(set)
        for values in product(range(3), repeat=8):
            a, b = values[::2], values[1::2]
            common = sum(x > 0 and y > 0 for x, y in zip(a, b, strict=True))
            key = 4-a.count(0), 4-b.count(0), common, a.count(2), b.count(2)
            possible[key].add(sum(x == y == 2 for x, y in zip(a, b, strict=True)))
        for key in product(range(5), repeat=5):
            if key not in possible:
                with self.assertRaises(ValueError):
                    overlap(4, *key)
                continue
            low, high = overlap(4, *key)
            self.assertEqual(set(range(low, high+1)), possible[key])

    def test_wrong_types_and_horizon(self):
        with self.assertRaises(ValueError):
            changes(3, 1, dict(correct=1, flips=True, both=0), False)
        with self.assertRaises(ValueError):
            overlap(48, 3, 4, 1.0, 1, 2)
        with self.assertRaises(ValueError):
            list(report(835584))

    def test_first_two_blocks(self):
        from tools.residual.structured_continuation import PRIOR

        lines = PRIOR.with_name("EDIT-RETENTION.md").read_text().splitlines()
        records = list(report(933888))
        self.assertEqual(len(records), 14)
        self.assertEqual({r["pair_sha256"] for r in records},
                         {"b70f34b9b8f621f1424e9c87dcb8bcef975ecd9c6cb991eac2eeefb8f1cfef18"})
        for r in records:
            self.assertEqual(r["attempts"], 768)
            self.assertEqual(r["both"]+r["original_only"], 43 if r["branch"] == "continue" else 56)
            fields = ("branch", "edit", "both", "original_only", "edit_only", "neither", "flips",
                      "wrong_min", "wrong_max", "retained_min", "retained_max")
            self.assertIn("|"+"|".join(str(r[k]) for k in fields)+"|", lines)
