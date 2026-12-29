"""Checks on the paired branch effects and their replayed history."""

from collections import Counter
from copy import deepcopy
import unittest

from sss_tests.test_reader_rehearse_timeline import fixture, pick
from tools.residual.reader_keep_effects import FORK, LENGTH, MASK
from tools.residual.reader_keep_tables import SIZES, references, tables


def counts(old, treatment=None):
    # A continuation can leave the final score unchanged even after losing every start once.
    lines = Counter()
    for mask, n in old:
        off = mask >> FORK
        on = (off if treatment is None else (treatment & ~1) | (off & 1))
        lines[off | (on << LENGTH)] += n
    return [list(item) for item in sorted(lines.items())]


def examples():
    old = fixture()
    return old, {k: counts(v) for k, v in references(old).items()}


class Tables(unittest.TestCase):
    def test_same_reader(self):
        prior, pairs = examples()
        out = tables(prior, pairs)
        self.assertEqual({k: len(v) for k, v in out.items()}, SIZES)
        self.assertTrue(all(not (v["keep_only"] or v["discard_only"]) for v in out["partition"]))
        self.assertTrue(all(row["ties"] == 6 for row in out["signs"]))
        self.assertTrue(all(r["result"] == "no_common_sign" for r in out["gates"]))

    def test_first_loss_at_one_check_survives_in_retention_decision(self):
        prior, pairs = examples()
        for k, v in references(prior).items():
            if k[1] == "target" and k[-1] in ("path", "strict", "b_returned", "both", "both_strict"):
                if k[-1] in ("both", "both_strict"):
                    joint = Counter()
                    for original, n in v:
                        off = original >> FORK
                        joint[off | ((off & ~2) << LENGTH)] += n
                    pairs[k] = [list(row) for row in sorted(joint.items())]
                else:
                    pairs[k] = counts(v, MASK ^ 2)
        out = tables(prior, pairs)
        gate = dict(arm="target", interface="external")
        self.assertEqual(pick(out["gates"], decision="continuous", **gate)["result"], "cost")
        self.assertEqual(pick(out["gates"], decision="current", **gate)["result"], "no_common_sign")
        r = pick(out["progress"], seed=7612, arm="target", panel="fresh", elapsed=3072, metric="path")
        self.assertEqual((r["net"], r["continuous"], r["returned"], r["added"]), (0, -96, 96, 0))

    def test_familiar_regression_and_signs(self):
        prior, pairs = examples()
        for k, v in references(prior).items():
            if k[1] == "swap" and k[-1] in ("AA", "AA_strict"):
                pairs[k] = counts(v, MASK >> 1)
        out = tables(prior, pairs)
        r = pick(out["familiar"], seed=7613, arm="swap", panel="validation", elapsed=3072)
        self.assertEqual((r["discard"], r["keep"], r["net"], r["lower_programs"], r["endpoint_flag"]),
                         (288, 192, -96, 1, 1))
        r = pick(out["signs"], arm="swap", metric="AA", elapsed=3072, cohort="current")
        self.assertEqual((r["down"], r["common"]), (6, -1))

    def test_misaligned_six_view_count(self):
        prior, pairs = examples()
        k = (7613, "target", "validation", "AB")
        pairs[k] = counts(references(prior)[k], 0)
        with self.assertRaisesRegex(ValueError, "nested"):
            tables(prior, pairs)

    def test_repeated_or_missing_source(self):
        prior, pairs = examples()
        bad = deepcopy(prior)
        bad[7614]["histories"].append(bad[7614]["histories"][0])
        with self.assertRaises(ValueError):
            tables(bad, pairs)
        pairs.popitem()
        with self.assertRaises(ValueError):
            tables(prior, pairs)
        with self.assertRaises(ValueError):
            tables({7612: prior[7612]}, pairs)
