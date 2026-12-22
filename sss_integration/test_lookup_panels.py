import unittest
import copy
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from sss.records import digest
from sss.suites.ascii_school import SKILLS
from sss.suites.ascii_school.exercises import one
from sss.suites.ascii_school.lookup_plan import common_exclusions, plan, plan_identity
from sss.suites.ascii_school.school import School, prepare
from sss_integration.lookup_contract import read, seal
from sss_integration.lookup_panels import audit_training, build, freeze_contract, prompt, verify_contract


class LookupPanelsTests(unittest.TestCase):
    def setUp(self):
        self.host = SimpleNamespace(school=SimpleNamespace(manifest={"test": "synthetic"}))

    def test_panels_are_disjoint_complete_and_deterministic(self):
        first = build(self.host, (3073, 3074), {"a" * 64})
        second = build(self.host, (3073, 3074), {"a" * 64})
        self.assertEqual(first["panel_digests"], second["panel_digests"])
        seen = {"a" * 64}
        for panel in [first["retained"], *first["fresh"].values()]:
            ids = {r[0] for r in panel}
            self.assertEqual(len(ids), 168)
            self.assertFalse(ids & seen)
            self.assertEqual(Counter(r[2] for r in panel), Counter({s: 8 for s in SKILLS}))
            seen.update(ids)

    def test_practice_exclusion_removes_a_candidate_from_all_panels(self):
        initial = build(self.host, (1,), set())
        banned = initial["retained"][0][0]
        result = build(self.host, (1,), {banned})
        self.assertNotIn(banned, {r[0] for r in result["retained"]})
        self.assertNotIn(banned, {r[0] for r in result["fresh"][1]})
        self.assertNotEqual(initial["panel_digests"], result["panel_digests"])

    def test_rejects_noncontiguous_window(self):
        with self.assertRaisesRegex(ValueError, "contiguous"):
            build(self.host, (1, 3), set())

    def test_fresh_prompt_inside_training_transcript_is_rejected(self):
        with TemporaryDirectory() as directory:
            bank = Path(directory) / "synthetic"
            prepare(bank, practice=8, checks=8)
            school = School(bank, "a" * 64)
            guard = school.guard(None, None, round_examples=42)
            lessons, pools = guard._materialize({"lesson_ids": []})
            plans = [plan(guard, lessons, pools, {}, (1,), character * 64) for character in "bcd"]
            excluded = common_exclusions(plans)
            panels = build(SimpleNamespace(school=school), (1,), excluded)
            audit_training(guard, lessons, plans, panels)
            sources = [{"seed": seed, "candidate": p["parent"], "checkpoint": "e" * 64,
                        "manifest": "f" * 64} for seed, p in zip((4201, 4202, 4203), plans)]
            receipt = freeze_contract(guard, lessons, plans, panels, "a" * 40, sources)
            verify_contract(guard, lessons, plans, panels, receipt, "a" * 40, sources)
            path = Path(directory) / "receipt.json"
            pin = seal(path, receipt)
            verify_contract(guard, lessons, plans, panels, read(path, pin), "a" * 40, sources)
            self.assertNotIn(panels["retained"][0][0], str(receipt))
            self.assertEqual([p["seed"] for p in receipt["parents"]], [4201, 4202, 4203])
            with self.assertRaisesRegex(ValueError, "contract changed"):
                verify_contract(guard, lessons, plans, panels, receipt, "b" * 40, sources)
            with self.assertRaisesRegex(ValueError, "Wrong parent sources"):
                freeze_contract(guard, lessons, plans, panels, "a" * 40,
                                [dict(sources[0], candidate="0" * 64), *sources[1:]])
            identity, pair, _ = panels["retained"][0]
            fresh_prompt = prompt(identity, pair)
            bad = {"skill_id": "ascii.lookup", "row": one("lookup", "X" + fresh_prompt, "x")}
            tampered = copy.deepcopy(plans)
            bad_id = digest(bad)
            tampered[0]["schedule"][0]["treatment"][0] = bad_id
            tampered[0]["replacements"][bad_id] = bad
            tampered[0]["excluded"] = tampered[0]["excluded"] | {bad["row"]["id"]}
            tampered[0]["identity"] = plan_identity(tampered[0])
            changed_panels = build(SimpleNamespace(school=school), (1,), common_exclusions(tampered))
            self.assertEqual(identity, changed_panels["retained"][0][0])
            with self.assertRaisesRegex(ValueError, "Evaluation prompt/token"):
                audit_training(guard, lessons, tampered, changed_panels)
            altered = dict(panels, panel_digests={**panels["panel_digests"], "1": "bad"})
            with self.assertRaisesRegex(ValueError, "Panel changed"):
                audit_training(guard, lessons, plans, altered)
            changed = copy.deepcopy(plans)
            key = next(iter(changed[0]["replacements"]))
            changed[0]["replacements"][key]["row"]["id"] = "changed"
            with self.assertRaisesRegex(ValueError, "Missing or changed planned lesson"):
                audit_training(guard, lessons, changed, panels)
            altered = dict(panels, practice_exclusion_digest="bad")
            with self.assertRaisesRegex(ValueError, "Wrong practice exclusions"):
                audit_training(guard, lessons, plans, altered)


if __name__ == "__main__":
    unittest.main()
