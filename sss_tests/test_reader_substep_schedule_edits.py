"""Check within-program bounds without reconstructing any real group identities."""

import unittest

from tools.residual.reader_substeps_schedule_edits import diagnose, difference, report, SEEDS


def fixture(mask, order, n=4):
    # Changing the key rotates the originals. Every incorrect answer is a shared dummy.
    right = set(i for i in range(n) if mask & (1 << i))
    after = set(i for i in range(n) if order & (1 << i))
    changed = {(i-1) % n for i in right}
    triple = right & after & changed
    strict = triple & {0, 2}
    k = dict(both=len(right & changed), flips=len(right | changed))
    r = dict(both=len(right & after), flips=len(right ^ after))
    stage = dict(exact=len(right), strict=len(strict), common=dict(families=n),
                 edits=dict(key=k, order=r), native=[n, n])
    path = dict(both=dict(n=n, exact=len(right)), first_miss=dict(n=0, exact=0),
                second_miss=dict(n=0, exact=0))
    return dict(membership=dict(n=n), stages=[stage]*4, dependency=dict(native=path)), triple, strict


def endpoints(text):
    pair = list(map(int, text.split("–")))
    return pair[0], pair[-1]


class FixedPrograms(unittest.TestCase):
    def test_known_intersections_and_losses(self):
        for mask in range(16):
            for order in range(16):
                curr, now, six = fixture(mask, order)
                for prior in range(16):
                    prev, before, old = fixture(prior, 15-order)
                    curr["change"] = dict(retained=len(six & old))
                    counts, (lo, hi) = diagnose(prev, curr, 4)
                    self.assertLessEqual(lo, len(now & before))
                    self.assertGreaterEqual(hi, len(now & before))
                    self.assertEqual(counts[4], 4-(mask | order).bit_count())
                    self.assertEqual(counts[5], counts[6])
                    lower, upper = endpoints(counts[5])
                    self.assertLessEqual(lower, len(now))
                    self.assertGreaterEqual(upper, len(now))

    def test_signed_bounds(self):
        self.assertEqual(difference((8, 11), (3, 6)), (2, 8))
        self.assertEqual(difference((3, 6), (8, 11)), (-8, -2))
        self.assertEqual(difference((0, 3), (1, 2)), (-2, 2))
        with self.assertRaises(ValueError):
            difference((2, 1), (0, 1))

    def test_explicit_final_pair_required(self):
        runs = {s: [dict(design=dict(seed=s, arch="packet", schedule="staged"),
                         rows=[dict(step=24576)])]*2 for s in SEEDS}
        with self.assertRaisesRegex(ValueError, "Wrong reading"):
            report("packet", "direct", runs, runs)
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            report("packet", "direct", runs, {})
