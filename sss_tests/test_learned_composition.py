import unittest

from sss.suites.ascii_school.learned.diagnose import (
    ALTERNATIVES, ERRORS, KEYS, PROGRAMS, STOP, Request, analyze, distinguish,
    graph_valid, panels, partition, probes, transitions, truth,
)


class AlternativePrograms(unittest.TestCase):
    def test_partition(self):
        a = dict(AA=17, AB=17, BB=19)
        for pair, want in (((17, STOP), "tie"), ((19, STOP), "BB"), ((22, STOP), "none"),
                           ((2, STOP), "invalid"), ((17, 0), "invalid"), ((21, STOP), "correct")):
            self.assertEqual(partition(pair, 21, a), want)
        self.assertEqual(partition((17, STOP), 17, a), "correct")

    def test_paired(self):
        a, b = {1: 1, 2: 0}, {1: 0, 2: 1}
        self.assertEqual(transitions(a, b), dict(retained=0, gained=1, lost=1, neither=0))
        with self.assertRaises(ValueError):
            transitions(a, {1: 0, 3: 1})

    def test_all_six_views(self):
        pairs = panels()["fresh"][:2]
        oracle = [[[[[Request(rows, k, ops).answer(), STOP] for k in KEYS]
                    for ops in PROGRAMS] for rows in pair] for pair in pairs]
        totals, groups, _ = analyze(pairs, oracle)
        self.assertEqual(totals["scores"]["crossing"]["n"], 48)
        self.assertEqual(totals["scores"]["noncrossing"]["n"], 24)
        self.assertEqual(totals["scores"]["omitted"]["strict"], 24)
        self.assertTrue(all(v["strict"] for v in groups.values()))
        for p in oracle:
            for view in p:
                view[2] = view[3]
        result, _, _ = analyze(pairs, oracle)
        self.assertEqual(result["comparisons"]["oracle_BB"]["matches"], 24)
        self.assertEqual(result["partition"]["oracle"]["correct"], 0)
        self.assertEqual(sum(result["partition"]["own"].values()), 24)

    def test_census_and_valid_changes(self):
        items, rejected = probes()
        covered = set()
        for _, key, name, changed, a, b in items:
            fixed = "BA" if name == changed else name
            x, y = truth(a, key), truth(b, key)
            self.assertNotEqual(graph_valid(a), graph_valid(b))
            self.assertNotEqual(x[changed], y[changed])
            self.assertEqual(x[fixed], y[fixed])
            for op in "AB":
                self.assertEqual(x[op], y[op])
            covered.add((name, changed))
        self.assertEqual(len(covered), 6)
        self.assertTrue(rejected)
        print("diagnostic pairs", len(items), rejected)
        for label, data in panels().items():
            result = distinguish(data)
            self.assertEqual(result["distinct"]["BB"], 12*len(data))
            print(label, result)


class Custody(unittest.TestCase):
    def test_admission_and_claim(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from sss.suites.ascii_school.learned.ledger import admit, key, existing, claim, stable
        grant = dict(owner="fixture", allocation="unit", start=0, until=3)
        for active, writer, room, now in ((1, 0, 14, 1), (0, 1, 14, 1), (0, 0, 9, 1), (0, 0, 20, 4)):
            with self.assertRaises(ValueError):
                admit(grant, active, writer, room, 10, 2, now=now)
        admit(grant, False, False, 12, 10, 2, now=1)
        with TemporaryDirectory() as d:
            root = Path(d)
            ident = key("E1", "a"*64, "b"*64, "direct", 123, 42, "c"*64, "d"*64)
            self.assertIsNone(existing(root, ident))
            with claim(root, ident, grant, "0"*64) as worker:
                with self.assertRaises(FileExistsError):
                    with claim(root, ident, grant, "0"*64):
                        self.fail()
                with self.assertRaisesRegex(ValueError, "Existing claim"):
                    existing(root, ident)
                worker.complete(dict(count=0), 1)
            self.assertEqual(existing(root, ident), dict(count=0))
            with self.assertRaises(ValueError):
                stable(worker.folder/"private.json", "0"*64)
            (worker.folder/"private.json").write_bytes(b"damaged")
            with self.assertRaises(ValueError):
                existing(root, ident)


class Design(unittest.TestCase):
    def test_pairing(self):
        from collections import Counter
        from sss.suites.ascii_school.learned.curriculum import COMMON, MATRICES, block, lesson_blocks, program
        arms = [list(lesson_blocks(7612, arm, 12)) for arm in MATRICES]
        self.assertEqual(*[[(t, k) for t, k, _ in stream] for stream in arms])
        for arm, rows in zip(MATRICES, arms, strict=True):
            for i in range(0, len(rows), 12):
                self.assertEqual(Counter(seq for _, _, seq in rows[i:i+12]), Counter(block(arm)))
                self.assertEqual(sorted(k for _, k, _ in rows[i:i+12]), list(range(12)))
        unseen = set(map(program, ((i, j) for i in range(4) for j in range(4))))
        for arm in MATRICES:
            unseen -= set(map(program, block(arm)))
        self.assertEqual(unseen, set(COMMON))
        for arm in ("binary", "curriculum"):
            lengths = Counter()
            for _, _, seq in lesson_blocks(7613, arm, 192):
                self.assertNotIn("BA", program(seq))
                lengths[len(seq)] += 1
            self.assertEqual(lengths, {2: 1536} if arm == "binary" else {2: 512, 3: 512, 4: 512})

    def test_generator(self):
        from sss.suites.ascii_school.learned.curriculum import COUNTS, feasible, bank, six, stratum
        for length in COUNTS:
            cases = feasible(length)
            self.assertEqual(len(cases), {2: 2, 3: 4, 4: 5, 8: 5}[length])
            print("Strata", length, {k: len(v) for k, v in cases.items()})
            example = bank("fresh", length)[0]
            for name, rows in cases.items():
                for i, path in enumerate(rows[:12]):
                    self.assertEqual(stratum(path), name)
                    self.assertEqual(len(six(example, i, path)), 6)
        a = bank("validation", binary=True)[0]
        for path in PROGRAMS:
            self.assertEqual(len(six(a, 2, path)), 6)

    def test_data(self):
        from sss.suites.ascii_school.learned.curriculum import verify_disjoint
        from sss.records import digest
        manifest = verify_disjoint()
        self.assertEqual(len(manifest), 17)
        print("Cohort", digest(manifest), manifest)


class ReportTests(unittest.TestCase):
    def test_distinguish_policy_from_answer(self):
        from sss.suites.ascii_school.learned.grading import judge
        from sss.suites.ascii_school.learned.curriculum import bank, solve_path
        example = bank("validation", binary=True)[0]
        a, b = solve_path(example, 0, (1, 0))
        first = [1, 0, 1, 0, 0, 0, a, 27, 1, 1]
        last = [1, 0, 0, 1, 1, a, b+14, 27, 1, 1]
        wrong = first.copy()
        wrong[2] = 0
        score = judge(example, 0, (1, 0), [wrong, last])
        self.assertEqual(score["first"], (1, "operation"))
        self.assertTrue(score["final"])
        self.assertFalse(score["path"])
        score = judge(example, 0, (1, 0), [last])
        self.assertFalse(score["final"])
        self.assertEqual(score["termination"], "early")
        score = judge(example, 0, (1, 0), [first, first])
        self.assertEqual(score["termination"], "budget")
        self.assertFalse(score["path"])
        score = judge(example, 0, (1, 0), [first, [*last[:7], 0, 1, 0]])
        self.assertEqual(score["first"], (2, "bad_stop"))

    def test_transition_reducer(self):
        from sss.suites.ascii_school.learned.statistics import trajectory
        a, z, labels, updated = {}, {}, [], []
        for i in range(4):
            for op in ("AA", "AB", "BA", "BB"):
                for group, yes in ((a, i < 2), (z, i % 2 == 0)):
                    group[(i//2, i, op)] = dict(original=yes, strict=yes, crossing=op in ("AA", "BB"))
            labels.append(("correct" if i < 2 else "invalid",)*2)
            updated.append(("correct" if i % 2 == 0 else "BB",)*2)
        result = trajectory(a, z, labels, updated)
        row = result["omitted_original"]
        self.assertEqual([row[k] for k in ("retained", "gained", "lost", "neither")], [1]*4)
        self.assertEqual(row["delta"]["mean"], 0)
        self.assertEqual(result["own"]["correct->BB"], 1)
