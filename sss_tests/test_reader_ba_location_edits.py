"""Test location, answer and edit accounting against explicit request memberships."""

from itertools import product
import unittest

from tools.residual.reader_ba_location_edits import EDITS, SEEDS, contrasts, partition


class LocationEdits(unittest.TestCase):
    def test_all_two_request_masks(self):
        for located, correct, *edits in product(range(4), repeat=7):
            strict = correct
            for edit in edits:
                strict &= edit
            pairs = {k: (mask & correct).bit_count() for k, mask in zip(EDITS, edits, strict=True)}
            p = partition(2, located.bit_count(), correct.bit_count(), (located & correct).bit_count(),
                          strict.bit_count(), pairs)
            self.assertEqual(p["located_wrong"], (located & ~correct).bit_count())
            self.assertEqual(p["exact_elsewhere"], (correct & ~located).bit_count())
            both = correct & edits[EDITS.index("key")] & edits[EDITS.index("order")]
            for k, mask in (("three", both), ("joint_three", both & located)):
                self.assertLessEqual(p[k+"_min"], mask.bit_count())
                self.assertLessEqual(mask.bit_count(), p[k+"_max"])

    def test_impossible_intersections(self):
        with self.assertRaises(ValueError):
            partition(5, 4, 4, 2, 0, dict.fromkeys(EDITS, 0))
        with self.assertRaises(ValueError):
            partition(5, 4, 4, 3, 0, dict.fromkeys(EDITS, 4))
        with self.assertRaises(ValueError):
            partition(5, 4, 4, True, 0, dict.fromkeys(EDITS, 0))

    @staticmethod
    def records():
        for seed, arch, split, family, arm in product(SEEDS, ("packet", "sequence"),
                ("practice", "validation"), ("familiar", "omitted"), ("answer", "both", "trace", "shift")):
            loc, exact, joint = (8, 6, 5) if arm == "both" else (2, 7, 1)
            yield dict(seed=seed, architecture=arch, split=split, program=family, signal=arm, step=36864,
                       one_step_90="fail", software_controls="pass", solver_strict=10, n=10,
                       native_both=loc, native_exact_both=joint, exact=exact, strict=0,
                       **{k+"_both": 4 for k in EDITS})

    def test_more_joint_successes_but_fewer_answers(self):
        result = list(contrasts(self.records(), 36864))
        self.assertEqual(len(result), 72)
        for row in result:
            self.assertEqual((row["delta_joint"], row["delta_exact_elsewhere"], row["delta_exact"]),
                             (4, -5, -1))
            self.assertEqual((row["delta_joint_three_min"], row["delta_joint_three_max"]), (0, 4))
            self.assertEqual(row["one_step_90"], "fail")

    def test_require_all_arms_and_software_controls(self):
        rows = list(self.records())
        for bad in (rows[:-1], rows[:-1]+rows[:1], rows[:-1]+[dict(rows[-1], software_controls="fail")]):
            with self.assertRaises(ValueError):
                list(contrasts(bad, 36864))
