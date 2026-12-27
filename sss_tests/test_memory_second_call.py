"""Positive and collapsed controls over the same first results."""

from collections import Counter
from dataclasses import replace
import unittest

from sss.suites.episodic_memory.algebra import Action, MODES, render
from sss.suites.episodic_memory.lexicon import IDS, LABEL, units
from sss.suites.episodic_memory.second_call import (
    ANSWER, CALL, EXECUTE, STOP, cases, classify, compare, prefixes, rename_parent, requests, same_id,
)
from sss.suites.episodic_memory.worlds import world


def simulate(items, mode, text_only=False):
    out = {}

    def insert(key, result):
        if out.setdefault(key, result) != result:
            raise ValueError("Identical prefix with different simulated decision")

    for c in items:
        for t in (c.trace, c.renamed):
            if t is None:
                continue
            first, supplied = prefixes(t, mode)
            def encode(a):
                return CALL, *units(render(a, mode, t.schema)), EXECUTE
            insert(first, encode(t.steps[0][0]))
            if len(t.steps) == 1:
                insert(supplied, (ANSWER, *units(t.answer), STOP))
            else:
                a = t.steps[1][0]
                insert(supplied, encode(Action("read",a.arg) if text_only else a))
            if c.renamed:
                insert(prefixes(t, mode, True)[1], (STOP,))
    return out


class SecondCall(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = tuple(cases())

    def test_frozen_mix_and_shared_contrasts(self):
        seen = Counter((c.panel,len(c.trace.steps)) for c in self.items)
        self.assertEqual(seen, {("composition",2):29, ("composition",1):3, ("atomic",2):8,
                                ("atomic",1):8, ("matched",2):32})
        for i in range(8):
            group = [c for c in self.items if c.panel == "matched" and c.index==i]
            self.assertEqual(len({c.trace.steps[0] for c in group}),1)
            self.assertEqual(len({c.renamed.steps[0] for c in group}),1)
            self.assertEqual({c.trace.steps[1][0].op for c in group},{"actor","link","parent","read"})

    def test_prompt_is_limited_to_one_result(self):
        for mode in MODES:
            self.assertEqual(len(requests(self.items,mode)),246)
            for c in self.items:
                first, (prefix,used) = prefixes(c.trace,mode)
                self.assertGreater(used,2)
                self.assertEqual(first[0],prefix[:len(first[0])])
                self.assertEqual(prefix[-1],IDS["<result_end>"])
                self.assertEqual(prefix.count(CALL),1)
                self.assertEqual(prefix.count(EXECUTE),1)
                self.assertNotIn(ANSWER,prefix)
                self.assertLess(max(prefix),LABEL)
                if c.renamed:
                    self.assertEqual(c.trace.answer,c.renamed.answer)
                    change = prefixes(c.renamed,mode)[1][0]
                    self.assertEqual(sum(a!=b for a,b in zip(change,prefix,strict=True)),1)
                    self.assertEqual(prefixes(c.trace,mode,True),prefixes(c.renamed,mode,True))

    def test_oracle_success_and_counterfactual(self):
        for mode in MODES:
            generated = simulate(self.items, mode)
            scores = compare(self.items, mode, generated)
            self.assertEqual(scores["contrasts"]["all_eight_exact"],8)
            self.assertEqual(scores["contrasts"]["same_clean"],0)
            for r in scores["rows"]:
                self.assertEqual(r["both"], r["n"])
                if "moved_exact" in r:
                    self.assertEqual(r["moved_exact"],r["n"])
                    self.assertEqual(r["hidden_id"],0)
            generated.pop(next(iter(generated)))
            with self.assertRaises(ValueError):
                compare(self.items,mode,generated)

    def test_exact_binding_with_wrong_operations(self):
        for mode in MODES:
            data = simulate(self.items, mode, True)
            result = compare(self.items,mode,data)
            self.assertEqual(result["contrasts"],dict(n=8,text_clean=8,text_both=8,
                                                        all_eight_exact=0,same_clean=8))
            for row in result["rows"]:
                if "moved_id" in row:
                    self.assertEqual(row["moved_text"],row["n"])
                    self.assertEqual(row["moved_id"],row["n"])
                    self.assertEqual(row["moved_exact"],row["n"] if row["skill"]=="follow" else 0)
            self.assertFalse(same_id(Action("count",2),Action("actor",2)))

    def test_invalid_and_missing_are_not_commands(self):
        for mode in MODES:
            for toks, expected in [((CALL,EXECUTE),"invalid"),((ANSWER,STOP),"answer"),
                                   ((STOP,),"invalid"),((CALL,), "limit"),((), "limit")]:
                self.assertEqual(classify(toks,mode,0),expected)
            outputs = {k:(CALL,) for k in requests(self.items,mode)}
            scores = compare(self.items,mode,outputs)
            self.assertEqual(scores["contrasts"]["same_clean"],0)
            self.assertTrue(all(r["choice_limit"] == r["n"] for r in scores["rows"]))

    def test_missing_and_mismatched_comparisons(self):
        c=next(c for c in self.items if c.panel=="matched")
        with self.assertRaises(ValueError):
            compare([c],"sql",simulate([c],"sql"))
        with self.assertRaises(ValueError):
            requests([replace(c,renamed=c.trace)],"sql")
        other = next(x for x in self.items if len(x.trace.steps)==1)
        with self.assertRaises(ValueError):
            rename_parent(world("atomic",0),other.trace)
