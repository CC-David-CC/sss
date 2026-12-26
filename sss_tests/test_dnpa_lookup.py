import unittest

from sss.suites.ascii_school.chat import text
from sss.suites.ascii_school.dnpa_lookup import generate, solve, verify


class DnpaLookupTests(unittest.TestCase):
    def test_deterministic_all_hops_fanouts_and_distractors(self):
        for hops in (1, 2, 3):
            for fanout in (1, 2, 4):
                for distractors in (0, 4, 12):
                    row = generate(4201, "practice", 17, hops, fanout, distractors)
                    self.assertEqual(row, generate(4201, "practice", 17, hops, fanout, distractors))
                    self.assertEqual(solve(text(row["items"][0])), text(row["items"][1]))
                    self.assertEqual(len(text(row["items"][0]).splitlines()) - 1,
                                     hops * fanout + distractors)
                    verify(row)

    def test_split_prompts_and_fact_tables_are_disjoint(self):
        groups = [[generate(4201, split, i, 1 + i % 3, 1 + i % 4, i % 13)
                   for i in range(96)] for split in ("practice", "validation", "heldout")]
        for key in ("id", "fact_digest"):
            sets = [{r[key] for r in rows} for rows in groups]
            self.assertTrue(all(len(s) == 96 for s in sets))
            self.assertFalse(sets[0] & sets[1] or sets[0] & sets[2] or sets[1] & sets[2])

    def test_oracle_rejects_ambiguous_or_missing_facts_and_wrong_answer(self):
        row = generate(1, "practice", 0, 2, 2, 3)
        prompt = text(row["items"][0])
        lines = prompt.splitlines()
        with self.assertRaisesRegex(ValueError, "Ambiguous"):
            solve(prompt + "\n" + lines[1])
        with self.assertRaisesRegex(ValueError, "Missing"):
            solve(lines[0] + "\nN255 R0 N254")
        row["items"][1]["content"][0]["text"] = "N999"
        with self.assertRaisesRegex(ValueError, "Wrong answer"):
            verify(row)


if __name__ == "__main__":
    unittest.main()
