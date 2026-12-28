"""Independent counts for the two views and the three nested callers."""

from itertools import product
import unittest

from sss_tests.test_reader_prevention_timeline import fake
from sss_tests.test_reader_switch_early import caller, panel
from tools.residual.reader_prevention_pairs import N, breakdown, reduce_pairs, stages


class PairedCalls(unittest.TestCase):
    def test_two_view_partition(self):
        # Each view can fail at A even with the true key (0), need the
        # true key (1), need restriction (2) or pass unassisted (3).
        cases = list(product(range(4), repeat=2))*6
        counts = [sum(a >= t and b >= t for a, b in cases) for t in (3, 2, 1)]
        self.assertEqual(stages(*counts), dict(paths=6, restriction_gain=18,
                                              supply_only=30, still_failed=42))
        for bad in ((-1, 1, 2), (2, 1, 2), (1, 2, 1), (0, 1, N+1), (False, 0, 0)):
            with self.assertRaises(ValueError):
                stages(*bad)

    def test_all_clocks_and_callers(self):
        rows = reduce_pairs(fake())
        self.assertEqual(len(rows), 4800)
        self.assertEqual(len({(r["seed"], r["panel"], r["offset"], r["arm"],
                               r["program"], r["edit"]) for r in rows}), len(rows))
        self.assertTrue(all(r["paths"] == r["value_paths"] == N and
                            r["lost"] == r["wrong_finals"] == r["toggled_paths"] == 0
                            for r in rows))

    def test_behavior_without_success(self):
        programs = panel("validation", True)["programs"]
        for index, name in enumerate(("self_full", "self_keys")):
            for entry in programs.values():
                entry["arms"][name] = caller(False, True)
            for r in breakdown(programs, "BA"):
                self.assertEqual(r["paths"], 0)
                self.assertEqual(r["behavior_only"], N)
                self.assertEqual(r["restriction_gain"], (1-index)*N)
                self.assertEqual(r["supply_only"], index*N)

    def test_inconsistent_callers(self):
        for name in ("self_keys", "swap", "true"):
            programs = panel("fresh", True)["programs"]
            for entry in programs.values():
                entry["arms"][name] = caller(name == "swap", True)
            with self.assertRaises(ValueError):
                list(breakdown(programs, "AB"))

    def test_alternative_reuses_same_wrong_second_request(self):
        programs = panel("validation", True)["programs"]
        for p in ("BA", "AA"):
            edit = programs[p]["arms"]["swap"]["edits"]["alternative"]
            edit["flips"] = edit["accepted_flips"] = 1
        with self.assertRaisesRegex(ValueError, "shared second"):
            list(breakdown(programs, "BA"))

    def test_no_subset(self):
        data = fake()
        data.pop(7612)
        with self.assertRaisesRegex(ValueError, "Missing seed"):
            reduce_pairs(data)
