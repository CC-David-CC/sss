import copy
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from sss.suites.ascii_school.lookup_plan import common_exclusions, plan, plan_identity
from sss.suites.ascii_school.school import School, prepare, verify


class LookupPlanTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        bank = Path(self.tmp.name) / "synthetic"
        prepare(bank, practice=8, checks=8)
        self.school = School(bank, "a" * 64)
        self.guard = self.school.guard(None, None, round_examples=42)
        self.lessons, self.pools = self.guard._materialize({"lesson_ids": []})
        self.cursors = {key: 0 for key in self.pools}

    def tearDown(self):
        self.tmp.cleanup()

    def test_pair_preserves_other_skills_masks_and_inputs(self):
        before = copy.deepcopy(self.cursors)
        result = plan(self.guard, self.lessons, self.pools, self.cursors, (3073, 3074), "b" * 64)
        self.assertEqual(self.cursors, before)
        self.assertEqual(result["identity"], plan(self.guard, self.lessons, self.pools,
                         self.cursors, (3073, 3074), "b" * 64)["identity"])
        self.assertTrue(set(self.school.tree.cases) <= result["excluded"])
        changed_count = 0
        for window in result["schedule"]:
            for original, changed in zip(window["control"], window["treatment"], strict=True):
                old = self.lessons[original]
                if old["skill_id"] != "ascii.lookup":
                    self.assertEqual(original, changed)
                    continue
                changed_count += 1
                new = result["replacements"][changed]
                old_ids, old_mask = verify(old["row"])
                new_ids, new_mask = verify(new["row"])
                self.assertEqual(old_mask, new_mask)
                self.assertEqual(len(old_ids), len(new_ids))
                self.assertEqual(old_ids[old_mask.index(1):], new_ids[new_mask.index(1):])
                self.assertIn(new["row"]["id"], result["excluded"])
        self.assertGreater(changed_count, 0)
        self.assertEqual(changed_count, len(result["replacements"]))
        self.assertEqual(result["final_cursors"], result["schedule"][-1]["cursors_after"])
        self.assertNotEqual(result["schedule"][0]["cursors_after"], before)

    def test_rejects_changed_source_and_bad_schedule(self):
        altered = copy.deepcopy(self.lessons)
        key = next(iter(altered))
        altered[key]["row"]["id"] = "changed"
        with self.assertRaisesRegex(ValueError, "Changed practice pool"):
            plan(self.guard, altered, self.pools, self.cursors, (1, 2), "b" * 64)
        with self.assertRaisesRegex(ValueError, "contiguous"):
            plan(self.guard, self.lessons, self.pools, self.cursors, (1, 3), "b" * 64)
        with self.assertRaisesRegex(ValueError, "parent"):
            plan(self.guard, self.lessons, self.pools, self.cursors, (1, 2), "bad")
        with self.assertRaisesRegex(ValueError, "cursors"):
            plan(self.guard, self.lessons, self.pools, {"unknown": 1}, (1, 2), "b" * 64)

    def test_three_seed_union_covers_every_treatment_and_rejects_mismatch(self):
        plans = [plan(self.guard, self.lessons, self.pools, self.cursors, (1, 2),
                      character * 64) for character in "bcd"]
        excluded = common_exclusions(plans)
        for p in plans:
            self.assertTrue(p["excluded"] <= excluded)
            self.assertTrue({r["row"]["id"] for r in p["replacements"].values()} <= excluded)
        with self.assertRaisesRegex(ValueError, "Distinct parents"):
            common_exclusions([plans[0]] * 3)
        bad = dict(plans[2], schedule=[dict(plans[2]["schedule"][0], round=3)])
        bad["identity"] = plan_identity(bad)
        with self.assertRaisesRegex(ValueError, "Different windows"):
            common_exclusions([plans[0], plans[1], bad])
        bad = dict(plans[2], protected_ids_digest="different")
        bad["identity"] = plan_identity(bad)
        with self.assertRaisesRegex(ValueError, "Different protected cases"):
            common_exclusions([plans[0], plans[1], bad])
        plans[0]["schedule"][0]["control"][0] = "changed"
        with self.assertRaisesRegex(ValueError, "Plan changed"):
            common_exclusions(plans)


if __name__ == "__main__":
    unittest.main()
