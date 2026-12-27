"""Reproduce the isolated-practice graphic and reject confounded comparisons."""

from copy import deepcopy
import json
import unittest
from xml.etree import ElementTree as ET

from tools.residual.reader_substeps_field_chart import ROOT, SEEDS, draw, load, prepare


class FieldChart(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.end = 36864
        cls.blocks = load(cls.end)
        cls.pairs = json.loads((ROOT/f"p4-pairs-{cls.end}.json").read_bytes())

    def test_frozen_chart_separates_prompts_and_composition(self):
        output = draw(self.blocks, self.pairs, self.end)
        self.assertEqual(output, (ROOT/f"p4-fields-{self.end}.svg").read_text())
        svg = ET.fromstring(output)
        self.assertEqual(svg.get("viewBox"), "0 0 1440 1280")
        self.assertEqual(svg.get("role"), "img")
        self.assertEqual({el.tag.split("}")[-1] for el in svg.iter()},
                         {"svg", "title", "desc", "rect", "path", "g", "text", "circle"})
        labels = [el.text for el in svg.iterfind(".//{*}text")]
        self.assertEqual([x for x in labels if x.startswith("Loop ")],
                         ["Loop 560 / 576", "Loop 576 / 576", "Loop 574 / 576"])
        self.assertEqual(labels.count("Direct 0 / 576"), 3)
        self.assertIn("2 of 3 readers retained", output)
        self.assertNotIn("FINAL CHECKPOINT", output)
        self.assertEqual([x for x in labels if x.startswith("+")],
                         ["+461", "+438", "+221", "+240", "+203", "+213"])

    def test_distinguish_current_from_two_consecutive_passes(self):
        curves = prepare(self.blocks, self.pairs, self.end)
        self.assertEqual([r[-1].kept for r in curves.values()], [897, 1028, 1060])
        last = curves[7612][-1]
        self.assertEqual((last.practice, last.strict, last.kept, last.replay), (1396, 952, 897, 919))
        self.assertEqual([r[-1].passes() for r in curves.values()], [False, True, True])

    def test_changed_pins_or_overlaps(self):
        pairs = deepcopy(self.pairs)
        pairs["7612"]["pins"] = pairs["7613"]["pins"]
        with self.assertRaisesRegex(ValueError, "Different runs"):
            prepare(self.blocks, pairs, self.end)
        for panel in ("validation", "fresh"):
            pairs = deepcopy(self.pairs)
            pairs["7612"]["counts"][panel]["gained"] += 1
            with self.assertRaisesRegex(ValueError, "Impossible overlap"):
                prepare(self.blocks, pairs, self.end)

    def test_panel_or_population_mixup(self):
        def changed():
            blocks = dict(self.blocks)
            blocks[7612] = [*blocks[7612][:-1], deepcopy(blocks[7612][-1])]
            return blocks, blocks[7612][-1]["rows"][0]["scores"]

        for panel in ("practice", "validation", "fresh"):
            blocks, data = changed()
            data[panel]["selection"]["conflict"]["membership"]["n"] -= 1
            with self.assertRaisesRegex(ValueError, "field population"):
                prepare(blocks, self.pairs, self.end)
        blocks, data = changed()
        data["fresh"]["native"]["cells"]["omitted"]["membership"]["n"] = 1728
        with self.assertRaisesRegex(ValueError, "BA population"):
            prepare(blocks, self.pairs, self.end)
        blocks, data = changed()
        data["fresh"]["reuse"]["30"]["free"]["omitted"]["membership"]["strict"] = True
        with self.assertRaisesRegex(ValueError, "two-read count"):
            prepare(blocks, self.pairs, self.end)

    def test_no_substitute_history_or_early_final(self):
        for history in (self.blocks[7612][1:], self.blocks[7613]):
            with self.assertRaisesRegex(ValueError, "Incomplete"):
                prepare({**self.blocks, 7612: history}, self.pairs, self.end)
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            prepare(self.blocks, self.pairs, 49152)
        with self.assertRaisesRegex(ValueError, "Unregistered"):
            prepare({s: self.blocks[s] for s in SEEDS[:-1]}, self.pairs, self.end)
