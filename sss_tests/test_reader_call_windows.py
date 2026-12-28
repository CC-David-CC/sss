from collections import defaultdict
from itertools import product
import unittest

from tools.residual.reader_call_windows import interval, transfer


class WindowBounds(unittest.TestCase):
    def test_four_starts_all_assignments(self):
        # Early categories are neither, one or both (non-strict), or strict.
        # Late categories are failed path, both original only, or strict.
        # Only the recorded margins, including the strict intersection, are given.
        n = 4
        states = list(product(range(3), repeat=n))
        known = defaultdict(set)
        for a, b in product(states, repeat=2):
            paired = list(zip(a, b))
            evidence = a.count(0), a.count(2), n-b.count(0), b.count(2), paired.count((2, 2))
            truth = paired.count((0, 1))+paired.count((0, 2)), paired.count((0, 2))
            known[evidence].add(truth)
        for key, reachable in known.items():
            whole, strict = zip(*reachable)
            self.assertEqual(transfer(n, *key), (min(whole), max(whole), min(strict), max(strict)))

    def test_previous_strict_can_tighten_a_bound(self):
        # All strict groups change. The lone previous miss must pass now.
        self.assertEqual(transfer(5, 1, 4, 1, 1, 0), (1, 1, 1, 1))

    def test_reject_inconsistent_or_nonintegral_counts(self):
        for case in [(2, 2, 1, 0, 0, 0), (2, 0, 2, 2, 2, 1),
                     (2, 1, 1, 1, 2, 1), (2, 0, 0, 2, 1, 1), (2, True, 1, 1, 0, 0)]:
            with self.assertRaises(ValueError):
                transfer(*case)

    def test_counting_both_directions(self):
        old = dict(neither=4, both=1, strict=1, native_strict=2)
        new = dict(neither=1, both=4, strict=3, native_strict=1)
        path = dict(retained=0, lost=1, gained=3)
        native = dict(retained=1, lost=1, gained=0)
        row = interval(5, old, new, path, native)
        self.assertEqual([row[k] for k in ("neither_to_both_min", "neither_to_both_max",
                                           "neither_to_strict_min", "strict_to_neither_min",
                                           "both_to_neither_max", "path_kept", "native_kept")],
                         [3, 4, 3, 0, 1, 0, 1])
        with self.assertRaises(ValueError):
            interval(5, old, new, native, path)
