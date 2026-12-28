"""Known success, turnover and intervention controls on a single synthetic table set."""

from copy import deepcopy
from functools import lru_cache
import unittest

from sss.suites.ascii_school.learned.comparisons import ScoreRow
from sss.suites.ascii_school.learned.curriculum import bank, solve_path
from sss.suites.ascii_school.learned.grading import groups
from sss.suites.ascii_school.structured_teaching import PAYLOAD, STOP
from sss_tests.test_composition_actions import saved
from tools.residual.learned.depth_pairs import READ, audit_paths, matched_depth


@lru_cache(maxsize=4)
def fixture(length):
    episodes = bank("fresh", length)[:1]
    return episodes, list(groups(episodes, length, depth=True))


def observed(length=3, miss=None):
    episodes, desc = fixture(length)
    events = []
    for i, (_, cases) in enumerate(desc):
        for j, (t, key, ops, _) in enumerate(cases):
            path = solve_path(episodes[t], key, ops)
            calls = []
            for p, (operation, value) in enumerate(zip(ops, path, strict=True)):
                final = int(p == length-1)
                correct_stop = (i, j, p) != miss
                calls.append([1, operation//2, operation % 2, int(p > 0), final,
                              path[p-1] if p else key, value+final*PAYLOAD,
                              STOP if correct_stop else -1, 1, int(correct_stop)])
                if not correct_stop:
                    break
            events.append(calls)
    raw = saved(episodes, desc, events)
    raw["cost"]["method"] = "online"  # Synthetic fixture only.
    raw.update(channel="token", intervention="unchanged")
    return ScoreRow(raw)


def panel(length, early, late):
    plain = observed(length)
    plain["channel"] = "plain"
    oracle = deepcopy(plain)
    oracle["assisted"] = True
    result = {("balanced", READ[-1], "depth-reference", length): dict(plain=plain, oracle=oracle)}
    for i, row in zip(READ, (early, late), strict=True):
        latent = deepcopy(row)
        latent["channel"] = "latent"
        result["balanced", i, "depth", length] = dict(token=row, latent=latent)
    return result


class DepthPairs(unittest.TestCase):
    def test_exact_strata_for_each_length(self):
        for length, count in [(2, 2), (3, 4), (4, 5), (8, 5)]:
            row = observed(length)
            names = audit_paths(row, length, "token", tables=1)
            self.assertEqual(len(names), count+1)
            self.assertEqual(row["scores"]["all"]["strict"], 12*count)

    def test_different_failures_same_total(self):
        data = panel(3, observed(miss=(0, 0, 0)), observed(miss=(1, 0, 1)))
        result = matched_depth(data, tables=1)["3"]
        row = result["retention"]["balanced"]["token"]["all"]
        self.assertEqual([row["strict"][k] for k in ("lost", "gained", "retained")], [1, 1, 46])
        self.assertEqual(result["packet_minus_token"]["balanced"]["all"]["retained"], 46)
        self.assertNotIn("trained_minus_zero_shot", result)

    def test_held_length_not_interpolated(self):
        before, after = observed(8), observed(8, (2, 4, 7))
        data = panel(8, before, after)
        pair = matched_depth(data, tables=1)["8"]["retention"]["balanced"]["token"]["all"]
        self.assertEqual((pair["strict"]["retained"], pair["original"]["retained"]), (59, 60))
        data.pop(("balanced", READ[0], "depth", 8))
        self.assertEqual(matched_depth(data, tables=1), {})

    def test_compare_both_channels_and_curricula(self):
        data = panel(2, observed(2), observed(2, (2, 0, 1)))
        for i in READ:
            v = observed(2)
            packet = observed(2, (2, 0, 1))
            packet["channel"] = "latent"
            data["curriculum", i, "depth", 2] = dict(token=v, latent=packet)
        row = matched_depth(data, tables=1)["2"]
        self.assertEqual(row["trained_minus_zero_shot"]["token"]["all"]["gained"], 1)
        self.assertEqual(row["packet_minus_token"]["curriculum"]["all"]["lost"], 1)

    def test_forbid_assistance_or_a_wrong_channel(self):
        fixture = observed()
        for name, x in [("shifted", True), ("assisted", True), ("channel", "plain"),
                        ("intervention", "donor")]:
            row = deepcopy(fixture)
            row[name] = x
            with self.assertRaisesRegex(ValueError, "channel"):
                audit_paths(row, 3, "token", tables=1)

    def test_opposite_failure_location(self):
        row = observed(miss=(0, 0, 0))
        row["scores"]["all"]["survived_1"] += 1
        with self.assertRaisesRegex(ValueError, "survival"):
            audit_paths(row, 3, "token", tables=1)

    def test_mismatched_panel(self):
        row = observed()
        with self.assertRaisesRegex(ValueError, "program"):
            audit_paths(row, 4, "token", tables=1)
        row["ids"] = "f"*64
        with self.assertRaisesRegex(ValueError, "program"):
            audit_paths(row, 3, "token", tables=1)
