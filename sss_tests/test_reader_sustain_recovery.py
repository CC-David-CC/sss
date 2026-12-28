"""Separate persistence, return after a miss and first acquisition on fictional starts."""

import unittest

from sss_tests.test_reader_sustain_timeline import fixture
from tools.residual.reader_sustain_recovery import N, OFFSETS, partition, report


def mask(*offsets):
    return sum(1 << OFFSETS.index(t) for t in offsets)


class Recovery(unittest.TestCase):
    def test_five_routes_to_a_late_pair(self):
        late = mask(4608, 6144)
        counts = sorted([[65535, 2], [late | mask(3200, 3584), 3], [late | mask(3200), 5],
                         [late | mask(3072), 7], [late | mask(8, 3584), 11], [late, 13],
                         [mask(3072, 6144), 17], [mask(0, 4608), 19], [0, 19]])
        self.assertEqual(partition(counts), dict(at_start=21, at_3200=10, seen_then_missing=54,
                         never_by_3200=32, lost_from_3072=24, late_pair=41, continuous=2, steady_since_3200=3,
                         gap_3584=5, recovered=18, new=13, recovered_from_3072=7, last_only=17))

    def test_ceiling_and_full_recovery_can_coexist(self):
        r = partition([[mask(0, 3072, 4608, 6144), N]])
        self.assertEqual((r["at_start"], r["continuous"], r["recovered_from_3072"]), (N, 0, N))

    def test_late_equality_with_disjoint_starts(self):
        r = partition([[mask(4608), N//2], [mask(6144), N//2]])
        self.assertEqual((r["late_pair"], r["last_only"], r["never_by_3200"]), (0, N//2, N))

    def test_no_opportunity_for_recovery(self):
        r = partition([[65535, N]])
        self.assertEqual((r["continuous"], r["seen_then_missing"], r["recovered"]), (N, 0, 0))

    def test_reject_impossible_histories(self):
        for bad in ([[1, 96], [1, 0]], [[65536, 96]], [[1, 95]], [[True, 96]], [[4, 20], [3, 76]]):
            with self.assertRaises(ValueError):
                partition(bad)

    def test_analysis_matches_fixed_late_rule(self):
        rows = report(fixture())
        self.assertEqual(len(rows), 36)
        for r in rows:
            self.assertLessEqual(r["recovered_from_3072"], r["lost_from_3072"])
            self.assertLessEqual(r["recovered"], r["seen_then_missing"])
            self.assertLessEqual(r["new"], r["never_by_3200"])
            self.assertLessEqual(r["room_to_beat_high"], N-r["at_start"])
