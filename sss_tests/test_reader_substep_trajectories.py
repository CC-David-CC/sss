from copy import deepcopy
import unittest

from tools.residual.reader_substeps_trajectories import cohort, fields, linked, report, retained, value


class PairedExposure(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.arms = cohort("packet", "staged", 36864)

    def test_wrong_width_and_mixed_architecture(self):
        # Synthetic metadata exercises the checks. No sequence results implied.
        v, f, _ = deepcopy(self.arms[7612])
        v["design"]["arch"] = "sequence"
        with self.assertRaisesRegex(ValueError, "Probe drift"):
            value(v)
        for row in v["rows"][1:]:
            row["interval"].extend([0.]*4)
        value(v)
        with self.assertRaisesRegex(ValueError, "switch"):
            fields(f, v)
        f["design"]["arch"] = "sequence"
        with self.assertRaisesRegex(ValueError, "interval"):
            fields(f, v)
        for row in f["rows"]:
            row["interval"].extend([0.]*4)
        fields(f, v)

    def test_same_budgets_and_same_order_within_schedule(self):
        trial = self.arms[7613][-1]
        for key in ("order", "initial", "panels", "composition", "tokens", "torch"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                linked(trial, dict(design={**trial["design"], key: "wrong"}))
        linked(trial, dict(design={**trial["design"], "schedule": "direct", "order": "different"}))
        with self.assertRaisesRegex(ValueError, "history"):
            report(self.arms)
        with self.assertRaisesRegex(ValueError, "cohort"):
            report({7612: self.arms[7612]})

    def test_both_panels_must_retain_the_same_groups_over_time(self):
        data = deepcopy(self.arms[7612][-1]["rows"][-1]["scores"])
        for split in ("fresh", "validation"):
            data[split]["native"]["cells"]["omitted"]["change"]["retained"] = 519
        self.assertTrue(retained(data, "omitted"))
        data["validation"]["native"]["cells"]["omitted"]["change"]["retained"] = 518
        self.assertFalse(retained(data, "omitted"))

    def test_missing_three_way_overlap_gives_bounds(self):
        from tools.residual.reader_substeps_trajectories import new_bounds

        def scores(success, retained=0):
            return dict(membership=dict(n=10, strict=success), change=dict(retained=retained))

        for old, expected in ((0, (6, 6)), (2, (4, 6)), (7, (0, 3)), (10, (0, 0))):
            self.assertEqual(new_bounds(scores(old), scores(8, 6)), expected)
        with self.assertRaises(ValueError):
            new_bounds(scores(3), scores(5, 6))
