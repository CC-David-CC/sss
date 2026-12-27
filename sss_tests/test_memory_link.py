"""Controls for the registered second-decision audit. No model required."""

from copy import deepcopy
import unittest

from sss.suites.episodic_memory.second_call import (
    Action, ANSWER, CALL, EXECUTE, STOP, cases, compare, prefixes, render, requests, units,
)
from tools.residual.memory_link import CONDITIONS, check_row, export, review, validate
from tools.residual.memory_six import load


def examples(mode, text_only=False):
    """A correct teacher and a reader with perfect ID use but a fixed field."""
    items = tuple(cases())
    generated = {key: (STOP,) for key in requests(items, mode)}
    for item in items:
        for t in (item.trace, item.renamed):
            if t is None:
                continue
            first, clean = prefixes(t, mode)

            def command(action):
                return CALL, *units(render(action, mode, t.schema)), EXECUTE

            generated[first] = command(t.steps[0][0])
            if len(t.steps) == 1:
                generated[clean] = (ANSWER, *units(t.answer), STOP)
            else:
                target = t.steps[1][0]
                if item.renamed and text_only:
                    target = Action("read", target.arg)
                generated[clean] = command(target)
    return compare(items, mode, generated)


class MemoryLink(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.baseline = load()
        cls.pins = {}
        cls.inputs = []
        for i, (mode, arch) in enumerate(CONDITIONS):
            ref = cls.baseline[mode, arch][125000]
            scores = {k: int(ref[v]) for k, v in (("first", "ops_first"), ("actions", "ops_all_calls"),
                      ("given_results", "ops_given_results"), ("exact", "new_ops"))}
            pin = format(i+1, "064x")
            cls.pins[f"{arch}-{mode}-125000"] = pin
            cls.inputs.append(dict(result=dict(arch=arch, mode=mode, checkpoint=pin, panels="a"*64,
                                               step=125000, parameters=30482944, seed=7701,
                                               reference=scores, **examples(mode))))
        cls.records = export(cls.inputs, cls.pins, cls.baseline)

    def test_exact_reader(self):
        self.assertEqual(len(validate(self.records, self.baseline)), 6)
        for record in self.records:
            self.assertFalse(set(record) & {"panels", "checkpoint", "seconds", "peak"})
            self.assertEqual(record["contrasts"]["all_eight_exact"], 8)
            for r in record["rows"]:
                self.assertEqual(r["both"], r["n"])
                self.assertEqual(r.get("hidden_id", 0), 0)

    def test_moving_right_id_is_insufficient(self):
        record = dict(self.records[0], **examples("compact", text_only=True))
        rows = review(record)
        for skill in ("grandparent", "follow_actor", "follow_parent"):
            r = rows["composition", skill, 2]
            self.assertEqual([r[k] for k in ("moved_id", "moved_text", "moved_exact")], [8, 8, 0])
        self.assertEqual(rows["atomic", "follow", 2]["moved_exact"], 8)
        self.assertEqual(record["contrasts"]["text_both"], 8)
        self.assertEqual(record["contrasts"]["all_eight_exact"], 0)

    def test_changed_history_or_source(self):
        for key, wrong in (("mode", "packet"), ("arch", "sequence"), ("seed", 7700), ("parameters", 3),
                           ("checkpoint", "0"*64), ("step", 12500), ("panels", "1"*64)):
            data = deepcopy(self.inputs)
            data[0]["result"][key] = wrong
            with self.subTest(key=key), self.assertRaises(ValueError):
                export(data, self.pins, self.baseline)
        records = deepcopy(self.records)
        records[0]["reference"]["actions"] = 1
        with self.assertRaises(ValueError):
            validate(records, self.baseline)

    def test_reject_unknown_or_impossible_counts(self):
        r = review(self.records[0])["composition", "follow_actor", 2]
        for key, value in (("n", 9), ("first", False), ("correct_id", 3), ("correct_op", 1),
                           ("choice_read", 5), ("choice_unknown", 0), ("moved_id", -1),
                           ("moved_text", 2), ("both", 7), ("hidden_exact", 1), ("extra", 2)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                check_row(dict(r, **{key: value}))

    def test_no_duplicate_or_missing_cohorts(self):
        r = self.records[0]
        for sub in (r["rows"][:-1], [*r["rows"], r["rows"][0]]):
            with self.assertRaises(ValueError):
                review(dict(r, rows=sub))
        separate = deepcopy(r)
        review(separate)["matched", "grandparent", 2]["moved_exact"] -= 1
        with self.assertRaisesRegex(ValueError, "shared question"):
            review(separate)
        with self.assertRaises(ValueError):
            review(dict(r, contrasts=dict(r["contrasts"], text_clean=1)))


class FrozenFindings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import json
        from tools.residual.memory_six import DATA
        cls.base = load()
        cls.records = json.loads((DATA/"link1m.json").read_bytes())
        cls.groups = validate(cls.records, cls.base)

    def test_original_agreement(self):
        from tools.residual.memory_link import comparisons
        self.assertEqual(list(comparisons(self.records, self.base)),
                         [(k, n, n) for k, n in zip(CONDITIONS, (8, 16, 8, 10, 8, 8), strict=True)])
        for d in self.records:
            c = d["contrasts"]
            self.assertEqual([v for k, v in c.items() if k != "n"], [0]*4)
            self.assertEqual(d["reference"]["actions"], 0)
            self.assertEqual(d["reference"]["exact"], 0)

    def test_field_counts(self):
        for key, rows in self.groups.items():
            def measures(panel, skill, *names):
                r = rows[panel, skill, 2]
                return tuple(r.get(name, 0) for name in names)
            self.assertEqual(measures("atomic", "follow", "moved_exact", "hidden_id"), (8, 0))
            self.assertEqual(rows["atomic", "fallback", 1]["both"], 8)
            hidden = 2 if key == ("sql", "packet") else 0
            self.assertEqual(measures("matched", "follow", "moved_exact", "hidden_id"), (8, hidden))
            for skill in ("follow_actor", "grandparent", "follow_parent"):
                for panel in ("matched", "composition"):
                    self.assertEqual(measures(panel, skill, "moved_exact", "correct_op"), (0, 0))
                    self.assertEqual(measures(panel, "follow_actor", "moved_text", "moved_id"), (8, 8))
                    self.assertEqual(measures(panel, "follow_parent", "choice_answer"), (8,))
                    link = (8, 3, 2, 0) if key == ("compact", "sequence") else (0, 0, 0, 8)
                    self.assertEqual(measures(panel, "grandparent", "choice_read", "correct_id",
                                              "moved_text", "choice_answer"), link)
                self.assertEqual(measures("matched", skill, "hidden_id"),
                                 (hidden if skill == "follow_actor" else 0,))

    def test_stop_and_continue_separately(self):
        for rows, success, action in zip(self.groups.values(), (3, 3, 0, 3, 3, 0),
                                         ("answer","answer","read","answer","invalid","answer"), strict=True):
            full = rows["composition", "recover_actor", 1]
            empty = rows["composition", "recover_actor", 2]
            self.assertEqual((full["first"], full["answer_exact"], full["n"]), (0, success, 3))
            self.assertEqual((empty["first"], empty["exact"], empty["choice_"+action], empty["n"]),
                             (0, 0, 5, 5))
            self.assertEqual(empty["text_right_id"], 5 if action == "read" else 0)

    def test_rebuild(self):
        from xml.etree.ElementTree import fromstring
        from tools.residual.memory_link import table
        from tools.residual.memory_six import DATA
        from tools.residual.memory_link_plot import render, categories
        picture = render(self.records, self.base)
        self.assertEqual(picture.encode(), (DATA/"link1m.svg").read_bytes())
        self.assertTrue(fromstring(picture).tag.endswith("}svg"))
        csv = table(self.records, self.base)
        self.assertEqual(csv.encode(), (DATA/"link1m.csv").read_bytes())
        self.assertEqual(len(csv.splitlines()), 67)
        for rows in self.groups.values():
            for (panel, *_), r in rows.items():
                if panel == "matched":
                    self.assertEqual(sum(categories(r)), 8)
                    self.assertTrue(all(x >= 0 for x in categories(r)))

    def test_reject_swapped_cohorts_and_bad_receipts(self):
        for k, v in (("prefixes", 245), ("reference", {}), ("reference", dict(self.records[0]["reference"], first=9))):
            with self.subTest(k=k), self.assertRaises(ValueError):
                validate([dict(self.records[0], **{k:v}), *self.records[1:]], self.base)
        with self.assertRaises(ValueError):
            validate([self.records[0], *self.records], self.base)
        with self.assertRaises(ValueError):
            validate(self.records[::-1], self.base)
