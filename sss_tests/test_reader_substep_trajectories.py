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

class StagedEndpoint(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.arms = cohort("packet", "staged")

    def test_complete_registered_exposure_and_frozen_aggregates(self):
        from sss.records import file_sha256
        from tools.residual.reader_substeps_fields import ROOT

        seals = {
            7612: "9bbd44926f135e1a03f5b403198a097fc9dc0a8a0142937819d411e94f8f8c38",
            7613: "295626e80e10b73d756e672897172dd0006287c06ed320109f3c2dba787b280c",
            7614: "707950246642e56e4996d61fb84b4bbc511866bb6a157f93ab69671c414cd638",
        }
        for seed, blocks in self.arms.items():
            path = ROOT/f"compare-{seed}-packet-staged-49152.json"
            self.assertEqual(file_sha256(path), seals[seed])
            raw = path.read_bytes()
            for term in (b'"groups"', b'"outputs"', b'/mnt/', b'/home/', b'hostname'):
                self.assertNotIn(term, raw)
            self.assertEqual(sum(b["design"]["tokens"] for b in blocks), 39321600)
            self.assertEqual(sum(r["interval"]["C"]["count"] for b in blocks[2:] for r in b["rows"]), 24576)
        written = (ROOT/"STAGED.md").read_text()
        for section in report(self.arms).values():
            self.assertIn(section, written)

    def test_late_gain_and_nonreplication_are_distinct_from_retention(self):
        for seed, exact, strict, kept in ((7612, 246, 78, 0), (7613, 47, 0, 0), (7614, 52, 0, 0)):
            blocks = self.arms[seed]
            end = blocks[-1]["rows"][-1]["scores"]
            cell = end["fresh"]["native"]["cells"]["omitted"]
            self.assertEqual((cell["stages"][-1]["exact"], cell["membership"]["strict"],
                              cell["change"]["retained"]), (exact, strict, kept))
            self.assertFalse(retained(end, "omitted"))
        row = self.arms[7612][-1]["rows"][-1]["scores"]["fresh"]
        self.assertEqual(row["native"]["cells"]["omitted"]["change"],
                         dict(retained=0, lost=1, gained=78))
        self.assertEqual(row["native"]["order"]["different"], dict(n=508, flips=501, both=217))
