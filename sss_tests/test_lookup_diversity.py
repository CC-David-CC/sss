import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from sss.records import digest
from sss.suites.ascii_school.chat import text
from sss.suites.ascii_school.exercises import one, question, rand
from sss.suites.ascii_school.lookup_diversity import vary
from sss.suites.ascii_school.school import School, prepare, verify


class LookupDiversityTests(unittest.TestCase):
    def setUp(self):
        self.lesson = {
            "skill_id": "ascii.lookup",
            "row": question(rand("lookup-diversity-fixture"), "lookup", 1),
        }

    def test_target_and_masks_stay_fixed_and_distractors_change(self):
        old = self.lesson["row"]
        new = vary(self.lesson, 1, set())["row"]
        old_ids, old_mask = verify(old)
        new_ids, new_mask = verify(new)
        self.assertEqual(new["tools"], old["tools"])
        self.assertEqual(text(new["items"][-1]), text(old["items"][-1]))
        self.assertEqual(new_mask, old_mask)
        self.assertEqual(len(new_ids), len(old_ids))
        old_header, *old_lines = text(old["items"][0]).split("\n")
        new_header, *new_lines = text(new["items"][0]).split("\n")
        self.assertEqual(old_header, new_header)
        self.assertEqual(sum(a == b for a, b in zip(old_lines, new_lines)), 1)
        self.assertEqual(vary(self.lesson, 1, set())["row"], new)
        self.assertNotEqual(vary(self.lesson, 2, set())["row"]["id"], new["id"])

    def test_rejects_protected_or_repeated_prompt(self):
        identity = vary(self.lesson, 1, set())["row"]["id"]
        with self.assertRaises(ValueError):
            vary(self.lesson, 1, {identity})

    def test_rejects_invalid_lesson_and_round(self):
        with self.assertRaises(ValueError):
            vary({**self.lesson, "skill_id": "ascii.copy"}, 1, set())
        with self.assertRaises(ValueError):
            vary(self.lesson, 0, set())
        with self.assertRaises(ValueError):
            vary({**self.lesson, "row": {**self.lesson["row"], "id": "wrong"}}, 1, set())

    def test_generated_lesson_passes_real_guard_and_embedded_fixture_is_rejected(self):
        with TemporaryDirectory() as directory:
            bank = Path(directory) / "synthetic"
            prepare(bank, practice=8, checks=8)
            school = School(bank, "a" * 64)
            guard = school.guard(None, None, round_examples=42)
            lessons, _ = guard._materialize({"lesson_ids": []})
            source = next(v for v in lessons.values() if v["skill_id"] == "ascii.lookup")
            generated = vary(source, 1, set(school.tree.cases))
            guard.validate_lessons({digest(generated): generated})
            protected = next(iter(school.tree.cases.values()))["prompt"]
            attack = {"skill_id": "ascii.lookup", "row": one("lookup", "X" + protected, "x")}
            with self.assertRaisesRegex(ValueError, "Evaluation prompt/token"):
                guard.validate_lessons({digest(attack): attack})


if __name__ == "__main__":
    unittest.main()
