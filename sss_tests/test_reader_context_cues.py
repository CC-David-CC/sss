from collections import Counter
from dataclasses import replace
import unittest

from sss.suites.ascii_school.reader_address import topology
from sss.suites.ascii_school.reader_context_cues import (
    DEPTHS, END, FAMILY, MASK, SEEDS, STOP, bank, budget, design, exposure, oracle, prompt,
)
from sss.suites.ascii_school.reader_context_depth import schedule


class ContextCues(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = bank()

    def test_no_header_or_answer_sequence_shortcut(self):
        original = self.cases["same"]
        targets = {prompt(t.goals[0], True) for t in original}
        self.assertEqual(len(targets), 48)
        self.assertEqual(Counter((t.goals[0].key, t.goals[0].ops) for t in original),
                         Counter({(k, (r,)): 2 for k in range(12) for r in (0, 1)}))
        for group in self.cases.values():
            for i, triple in enumerate(group):
                self.assertEqual(original[i].goals, triple.goals)
                for d in DEPTHS:
                    examples = triple.bank(d)
                    self.assertEqual(len(examples), (d+1)*len(FAMILY))
                    questions = [prompt(r, True) for r in examples]
                    self.assertEqual(len(set(questions[d::d+1])), 1)
                    self.assertTrue(all(q[1] == MASK for q in questions))
                    seen = []
                    for j in range(3):
                        seq = examples[j*(d+1):(j+1)*(d+1)]
                        x = [(prompt(r, True), r.answer()) for r in seq[:-1]]
                        seen.append(x)
                        self.assertFalse(any(q in targets for q, _ in x))
                        y = oracle(x, prompt(seq[-1], True))
                        self.assertEqual(y, (seq[-1].answer(), STOP) if d else None)
                    self.assertEqual([y for _, y in seen[0]], [y for _, y in seen[1]])
                    self.assertEqual([x for x, _ in seen[0]], [x for x, _ in seen[2]])
                    if d:
                        self.assertTrue(all(a[1] != b[1] for a, b in zip(seen[0], seen[2])))
                        self.assertNotEqual(oracle(seen[1], questions[d])[0], examples[d].answer())

    def test_both_rows_at_each_demo_key_exclude_both_targets(self):
        for name, group in self.cases.items():
            for t in group:
                answers = {g.answer() for g in t.goals}
                for row in t.demos:
                    for q in row:
                        values = {v for s, _, _, v in q.table if s == q.key}
                        self.assertEqual(len(values), 2)
                        self.assertTrue(values.isdisjoint(answers), (name, q.key))
                if name == "other":
                    support = t.demos[0][0].table
                    values = {v for k, _, _, v in support if k == t.goals[0].key}
                    self.assertEqual(len(values), 2)
                    self.assertTrue(values.isdisjoint(answers))

    def test_no_target_key_cue_and_reciprocal_support(self):
        other = self.cases["other"]
        pairs = {}
        for t in other:
            support, = {topology(q.table) for row in t.demos for q in row}
            source = topology(t.goals[0].table)
            self.assertNotEqual(source, support)
            pairs[source] = support
        self.assertEqual(len(pairs), 48)
        for source, support in pairs.items():
            self.assertEqual(pairs[support], source)
        for group in self.cases.values():
            for t in group:
                for goal, row in zip(t.goals, t.demos, strict=True):
                    self.assertNotIn(prompt(goal, True)[0], [prompt(q, True)[0] for q in row])

    def test_reject_false_contrasts(self):
        t = self.cases["same"][0]
        for d in (-1, True, 8):
            with self.assertRaises(ValueError):
                t.bank(d)
        with self.assertRaises(ValueError):
            replace(t, goals=(t.goals[0],)*3).validate()
        with self.assertRaises(ValueError):
            replace(t, demos=(t.demos[0],)*3).validate()
        with self.assertRaises(ValueError):
            oracle([(prompt(g[0], True), g[0].answer()) for g in t.demos], prompt(t.goals[0], True))
        with self.assertRaises(ValueError):
            oracle([], prompt(t.goals[0], False))

    def test_exposure_and_identity(self):
        for seed in SEEDS:
            self.assertEqual(exposure(seed, "explicit"), [False]*END)
            bits = exposure(seed, "latent")
            self.assertEqual(bits.count(True), END//2)
            groups = schedule(seed, "grouped-open8")
            for start in range(0, END, 768):
                hidden = [j for i in range(start, start+768) if bits[i] for j in groups[i]]
                self.assertEqual(Counter(hidden), Counter(dict.fromkeys(range(1536), 2)))
            self.assertEqual(design(seed, "latent", bits, self.cases)["gap_odds"], 4)
        with self.assertRaises(ValueError):
            exposure(7612, "choose-by-score")

    def test_cost_counts_all_slots(self):
        a, b = budget(END, False), budget(END)
        self.assertEqual(b["positions"], 9830400)
        self.assertEqual(a["requests"], 98304)
        self.assertEqual(b["score_entries"], 8*a["score_entries"])
        self.assertEqual(b["forward_matmul_flop"]-a["forward_matmul_flop"],
                         4*64*(b["score_entries"]-a["score_entries"]))
        with self.assertRaises(ValueError):
            budget(END+1)
