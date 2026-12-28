"""Reproduce the E1 trajectory counts and exercise the rule/stop controls offline."""

from collections import Counter
import csv
from itertools import product
import unittest

from sss.suites.ascii_school.learned.diagnose import probes, truth
from sss.suites.ascii_school.structured_teaching import STOP
from tools.residual.learned_edit_changes import (
    DOCUMENTS, FIELD_NAMES, SCHEDULES, SEEDS, SIZES, frequencies, outcomes, pair_label, render,
)


class Changes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pairs = probes()[0]
        cls.output = (DOCUMENTS / "e1-changes.csv").read_bytes()
        with (DOCUMENTS / "e1-changes.csv").open(encoding="ascii", newline="") as f:
            table = csv.DictReader(f)
            cls.fields = tuple(table.fieldnames)
            cls.rows = list(table)

    def histogram(self, seed=7612, schedule="staged", alt="BB", change="both"):
        group = [r for r in self.rows if (r["seed"], r["schedule"], r["alternative"], r["changes"]) ==
                 (str(seed), schedule, alt, change)]
        paths = {tuple(r[str(t)] for t in SCHEDULES[schedule]): int(r["tables"]) for r in group}
        self.assertEqual(len(paths), len(group))
        self.assertTrue(all(v > 0 for v in paths.values()))
        return paths

    def test_fixed_panels_no_duplicates_or_missing_cells(self):
        self.assertEqual(self.fields, FIELD_NAMES)
        self.assertEqual(len(self.pairs), 254)
        self.assertEqual(len({p[0] for p in self.pairs}), 48)
        verified = []
        for seed, schedule, alt in product(SEEDS, SCHEDULES, SIZES):
            for direction in ("BA", alt, "both"):
                counts = self.histogram(seed, schedule, alt, direction)
                self.assertEqual(sum(counts.values()), SIZES[alt][int(direction == "both")])
                for path, n in sorted(counts.items()):
                    self.assertTrue(set(path) <= {"BA", alt, "other"})
                    empty = ("", "") if schedule == "direct" else ()
                    verified.append((seed, schedule, alt, direction, *path, *empty, n))
        self.assertEqual(render(verified), self.output)

    def test_two_edits_agree_only_on_shared_sources(self):
        for seed, schedule, alt in product(SEEDS, SCHEDULES, SIZES):
            a, b, both = [self.histogram(seed, schedule, alt, d) for d in ("BA", alt, "both")]
            for i in range(len(SCHEDULES[schedule])):
                for rule in ("BA", alt):
                    x, y, joint = (sum(n for p, n in table.items() if p[i] == rule)
                                   for table in (a, b, both))
                    self.assertLessEqual(joint, min(x, y))
                    self.assertGreaterEqual(joint, x + y - (2 * SIZES[alt][0] - SIZES[alt][1]))

    def test_same_tables_changed_twice(self):
        paths = self.histogram()
        self.assertEqual(paths["BB", "BA", "BB", "BB"], 16)
        self.assertEqual(paths["BB", "BB", "BB", "BB"], 12)
        for index, expected in enumerate(((1, 36), (21, 17), (0, 42), (0, 44))):
            self.assertEqual(tuple(sum(n for p, n in paths.items() if p[index] == rule)
                                   for rule in ("BA", "BB")), expected)
        self.assertEqual(sum(n for p, n in paths.items() if p[1:3] == ("BA", "BB")), 20)
        for direction, switched in (("BA", 21), ("BB", 22)):
            c = Counter()
            for p, n in self.histogram(change=direction).items():
                if p[1] == "BA":
                    c[p[2]] += n
            self.assertEqual((c.total(), c["BB"], c["BA"]), (22, switched, 0))

    def test_other_seeds_and_direct_comparisons(self):
        for seed, final in ((7613, 1), (7614, 3)):
            paths = self.histogram(seed)
            self.assertEqual(sum(n for p, n in paths.items() if p[-1] == "BB"), final)
            self.assertEqual(sum(n for p, n in paths.items() if "BA" in p), 0)
        for seed in SEEDS:
            self.assertEqual(self.histogram(seed, "direct"), {("other", "other"): 44})

    def test_report_tables_match_all_paths(self):
        text = (DOCUMENTS / "E1-CHANGES.md").read_text()
        table = [[c.strip() for c in line.split("|")[1:-1]] for line in text.splitlines()
                 if line.startswith("|")]
        rows = []
        for i, step in enumerate(SCHEDULES["staged"]):
            counts = self.histogram()
            scores = [sum(n for p, n in counts.items() if p[i] == label) for label in ("BA", "BB", "other")]
            rows.append([f"{step:,}", *map(str, scores), str(sum(scores))])
        self.assertEqual(table[2:6], rows)
        rows = []
        for schedule, seed in product(SCHEDULES, SEEDS):
            cells = [str(seed), schedule.title()]
            for alternative in ("AA", "AB", "BB"):
                counts = self.histogram(seed, schedule, alternative)
                cells.append(" → ".join(str(sum(n for p, n in counts.items() if p[i] == "BA"))
                                        for i in range(len(SCHEDULES[schedule]))))
            rows.append(cells)
        self.assertEqual(table[8:], rows)
        ab = self.histogram(7614, alt="AB")
        self.assertEqual(sum(n for p, n in ab.items() if p[-1] == "AB"), 12)

    def test_known_rule_wrong_stop_and_mixed_answers(self):
        for _, key, alt, change, left, right in self.pairs:
            args = key, alt, change, left, right
            a, b = truth(left, key), truth(right, key)
            for rule in ("BA", alt):
                self.assertEqual(pair_label(*args, [[a[rule], STOP], [b[rule], STOP]]), rule)
            mixed = [[a["BA"], STOP], [b[alt], STOP]]
            self.assertEqual(pair_label(*args, mixed), "other")
            self.assertEqual(pair_label(*args, [[a["BA"], STOP], [b["BA"], 0]]), "other")
        with self.assertRaises(ValueError):
            pair_label(*args, [[True, STOP], [b["BA"], STOP]])
        with self.assertRaises(ValueError):
            pair_label(key, alt, change, left, left, mixed)

    def test_consistent_answer_on_repeated_source(self):
        responses = [[[truth(rows, key)["BA"], STOP] for rows in (left, right)]
                     for _, key, _, _, left, right in self.pairs]
        good = outcomes(self.pairs, responses)
        readings = {(s, a, t): good for s, a in product(SEEDS, SCHEDULES) for t in SCHEDULES[a]}
        paths = list(frequencies(readings))
        self.assertEqual(len(paths), 54)
        self.assertTrue(all(set(row[4:8]) <= {"BA", ""} for row in paths))
        with self.assertRaises(ValueError):
            outcomes(self.pairs, responses[:-1])
        with self.assertRaises(ValueError):
            outcomes(self.pairs + self.pairs[:1], responses + responses[:1])
        repeated = next(i for i, r in enumerate(self.pairs) if i and r[0] == self.pairs[0][0])
        responses[repeated][0][1] = 0
        with self.assertRaises(ValueError):
            outcomes(self.pairs, responses)
