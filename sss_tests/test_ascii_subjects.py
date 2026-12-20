import unittest
from collections import Counter, defaultdict
from sss.suites.ascii_school.subjects import (
    SKILLS,
    bank,
    build,
    tasks,
    generate,
    FAMILIES,
)
from sss.suites.ascii_school.chat import text, transcript
from sss.suites.ascii_school.exercises import rand
from sss.records import digest
from sss.suites.ascii_school import SKILLS as BASE


class Subjects(unittest.TestCase):
    def test_bank(self):
        self.assertEqual(len(SKILLS), 79)
        self.assertEqual(len(set(BASE) | set(SKILLS)), 100)
        seen = set()
        contexts = defaultdict(set)
        counts = Counter()
        for split, row in bank("test"):
            self.assertNotIn(row["id"], seen)
            seen.add(row["id"])
            question, context = text(row["items"][0]).split("\n")
            contexts[SKILLS[row["skill"]], context.lower()].add(split)
            ids, mask = transcript(row)
            self.assertGreater(sum(mask), 1)
            self.assertTrue(question)
            counts[split, row["skill"]] += 1
        self.assertTrue(all(len(v) == 1 for v in contexts.values()))
        self.assertEqual(len(counts), 237)
        for (split, k), n in counts.items():
            self.assertEqual(n, 128 if split == "practice" else 32)

    def test_partitions(self):
        p, l, c = build("test", digest("fixture"))
        self.assertEqual([len(t.cases) for t in p.trees], [2048, 2048, 960])
        self.assertEqual((len(l), len(c)), (10112, 5056))
        self.assertFalse(
            set(v["row"]["id"] for v in l.values())
            & {k for t in p.trees for k in t.cases}
        )

    def test_regenerate(self):
        for k in SKILLS:
            self.assertEqual(generate(k, "repeat"), generate(k, "repeat"))
        with self.assertRaises(ValueError):
            list(bank("test", (129, 1, 1)))

    def test_number_identities(self):
        from fractions import Fraction

        for i in range(100):

            def family(name):
                prompt, rows = tasks(name, rand(str(i)))
                return [int(pair.split("=")[1]) for pair in prompt.split()], dict(
                    zip(FAMILIES[name].split(), [v for q, v in rows], strict=True)
                )

            (a, b, c), r = family("numbers")
            self.assertEqual(r["quotient"] * b + r["remainder"], a)
            self.assertEqual(r["tens"] * 10 + r["ones"], a)
            self.assertEqual(2 * float(r["half"]), a)
            (a, b, c, d), r = family("units")
            self.assertEqual(Fraction(r["fraction_reduce"]), Fraction(a, b))
            self.assertEqual(
                r["fraction_compare"],
                "<"
                if Fraction(a, b) < Fraction(c, d)
                else ">"
                if Fraction(a, b) > Fraction(c, d)
                else "=",
            )
            self.assertEqual(Fraction(r["dollars"]) * 100, 100 * a + b)
            self.assertEqual(r["cents"], 100 * a + d)

    def test_constant_without_blind(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from sss.suites.ascii_school.subjects import prepare, constant_control

        with TemporaryDirectory() as d:
            root = Path(d) / "bank"
            prepare(root)
            (root / "blind.jsonl.gz").unlink()
            scores = constant_control(root)
            self.assertEqual(set(scores), set(SKILLS))
            self.assertTrue(all(0 <= i <= 32 for i in scores.values()))
            with (root / "practice.jsonl.gz").open("ab") as out:
                out.write(b"changed")
            with self.assertRaises(ValueError):
                constant_control(root)
