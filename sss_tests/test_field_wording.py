"""Verify synthetic prompts, sealed aggregate evidence and field-token scoring without PyTorch."""

from collections import Counter
from pathlib import Path
import json
from unittest import TestCase

from sss.records import digest, file_sha256
from sss.suites.episodic_memory.field_wording import (
    ANCHORS, FORMS, INPUTS, MODE, PANELS, VALUE_INPUTS, VERBS, bank, inspect, markers, rewrite, value_bank,
)
from sss.suites.episodic_memory.field_practice import groups
from sss.suites.episodic_memory.lexicon import IDS, prompt
from sss.suites.episodic_memory.second_call import prefixes
from tools.residual.field_coverage import PINS


class WordChoice(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.panels = bank()

    def test_identity(self):
        self.assertEqual(tuple(self.panels), PANELS)
        keys = {k: [(w.identity, t.task.skill, t.task.prompt, t.steps, t.answer)
                    for g in groups_ for w, t in g] for k, groups_ in self.panels.items()}
        self.assertEqual(digest(keys), INPUTS)
        for name, previous in ANCHORS.items():
            self.assertEqual(self.panels[name], tuple(groups(previous, 32)))
        for name, panel in self.panels.items():
            self.assertEqual(len(panel), 32)
            for same, ref in zip(panel, self.panels["read_standard"], strict=True):
                self.assertEqual(len(same), 4)
                for (_, t), (_, other) in zip(same, ref, strict=True):
                    self.assertEqual((t.steps, t.answer), (other.steps, other.answer))
                    for index in (0, 1):
                        self.assertTrue(inspect(t, index, markers(t, index, t.schema))["call"])

    def test_id_edit_keeps_answer(self):
        for panel in self.panels.values():
            for g in panel:
                for i in (0, 1):
                    t, u = g[i][1], g[i+2][1]
                    self.assertEqual(prefixes(t, MODE)[0], prefixes(u, MODE)[0])
                    self.assertEqual(prefixes(t, MODE, True), prefixes(u, MODE, True))
                    self.assertNotEqual(t.steps[1][0].arg, u.steps[1][0].arg)
                    self.assertEqual(t.answer, u.answer)

    def test_order_and_length(self):
        w, t = self.panels["read_standard"][0][0]
        for verb in VERBS:
            std, moved, short = [prompt(rewrite(w, t, verb, k)[1].task) for k in FORMS]
            self.assertNotEqual(std, moved)
            self.assertEqual(Counter(std), Counter(moved))
            self.assertEqual(len(short), len(std)-2)
            self.assertEqual(prompt(t.task).count(IDS["read"]), 1)
        for v, k in (("go", "short"), ("read", "new")):
            with self.assertRaises(ValueError):
                rewrite(w, t, v, k)

    def test_exposure(self):
        path = Path(__file__).resolve().parents[1]/"docs/residual/episodic-memory/wording-exposure.json"
        self.assertEqual(file_sha256(path), "6960cc58266ab8128db3aa30cb9c7ce8d2077280b0e59e55752dceae57b9ebfc")
        out = json.loads(path.read_bytes())
        self.assertEqual(tuple(out["parents"]), PINS)
        self.assertEqual(out["together"], out["apart"])
        for name in ("base", "ordinary", "together", "apart"):
            data = out[name]
            self.assertEqual(set(data), set(PANELS))
            for key, entry in data.items():
                self.assertEqual(entry["n"], 128)
                self.assertEqual(entry["first"], 0 if key == "schema" else 128)
                self.assertEqual(entry["known_verb"], 0 if key.startswith("follow_") else 128)
                if key not in ("read_standard", "schema"):
                    self.assertEqual(entry["same_body"], 0)
                if key != "read_standard":
                    self.assertEqual(entry["exact"], 0)
                if key == "schema":
                    self.assertEqual(entry["unseen_first"], ["origin"])
                    self.assertEqual(len(entry["unseen_in_practice"]), 7)
                else:
                    self.assertEqual(entry["unseen_in_practice"], ["follow"] if key.startswith("follow_") else [])
            self.assertEqual(data["read_standard"]["exact"], 64 if name in ("base", "ordinary") else 128)

    def test_emission_before_end(self):
        t = self.panels["read_standard"][0][0][1]
        tokens = markers(t, 1, t.schema)
        self.assertFalse(inspect(t, 1, tokens[:2])["field_token"])
        self.assertTrue(inspect(t, 1, tokens[:3])["field_unparsed"])
        self.assertTrue(inspect(t, 1, tokens)["call"])

    def test_content_edit_keeps_commands(self):
        panels = value_bank(self.panels)
        keys = {k: [(w.identity, t.task.skill, t.task.prompt, t.steps, t.answer)
                    for g in groups_ for w, t in g] for k, groups_ in panels.items()}
        self.assertEqual(digest(keys), VALUE_INPUTS)
        for name, panel in panels.items():
            for g, edited in zip(self.panels[name], panel, strict=True):
                for (_, t), (_, u) in zip(g, edited, strict=True):
                    self.assertEqual(t.steps[0], u.steps[0])
                    self.assertEqual(t.steps[1][0], u.steps[1][0])
                    self.assertNotEqual(t.steps[1][1], u.steps[1][1])
                    self.assertNotEqual(t.answer, u.answer)
