import hashlib
import unittest
from sss.records import digest
from sss.skill_panels import partition
from sss.suites.ascii_school.school import node


def leaf(i, n=32):
    x = node(f"test.{i}", f"Skill {i}")
    x["practice_lesson_ids"] = [digest(i)]
    for split in ("validation", "blind"):
        for j in range(n):
            prompt = f"{split} {i} {j}"
            x[split].append(
                dict(
                    prompt=prompt,
                    id=hashlib.sha256(prompt.encode()).hexdigest(),
                    checker=dict(name="fixture", version=1, case_id=str(j)),
                )
            )
    return x


class Groups(unittest.TestCase):
    def test_hundred(self):
        p = partition([leaf(i) for i in range(100)], digest("model"))
        self.assertEqual([len(t.cases) for t in p.trees], [2048, 2048, 2048, 256])
        records = [
            dict(id=r["id"], passed=True) for t in p.trees for r in t.rows("validation")
        ]
        self.assertTrue(p.validation(records)["meets_validation"])
        records[-1]["passed"] = False
        self.assertFalse(p.validation(records, [records[-1]["id"]])["meets_validation"])
        for bad in [records[:-1], records + records[:1]]:
            with self.assertRaises(ValueError):
                p.validation(bad)
        p.trees = p.trees[:-1]
        with self.assertRaises(ValueError):
            p.validation(records)

    def test_cross_panel_duplicates(self):
        for key in ("validation", "blind", "practice_lesson_ids"):
            leaves = [leaf(i, 1) for i in range(128)]
            max(leaves, key=lambda row: row["id"])[key] = leaves[0][key]
            with self.assertRaisesRegex(ValueError, "across trees"):
                partition(leaves, digest("model"))
