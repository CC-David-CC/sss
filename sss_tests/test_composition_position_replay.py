"""Cross-check original E2 scores, trace controls, matched gains and the rendered tables."""

from copy import deepcopy
from csv import DictReader
from io import StringIO
import json
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree

from tools.residual.learned.position_replay_chart import chart
from tools.residual.learned.position_replay_report import (
    EARLIER, FOLDER, N, ORDERS, PANELS, SEEDS, SETTINGS, STEPS,
    artifacts, audit_panel, load, movement,
)


class ReaderReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cells = load()
        cls.online = json.loads((EARLIER.parent/"E2-ONLINE/scores.json").read_bytes())
        cls.output = artifacts(cls.cells)

    def setUp(self):
        self.seed, self.panel = 7614, "validation"
        self.data = deepcopy(self.cells[self.seed, self.panel])
        self.rows = self.data["checkpoints"]["9216"]

    def rejected(self):
        with self.assertRaises(ValueError):
            audit_panel(self.seed, self.panel, self.data, self.online)

    def test_complete(self):
        self.assertEqual(len(self.cells), 6)
        for seed in SEEDS:
            for split in PANELS:
                cell = self.cells[seed, split]
                audit_panel(seed, split, cell, self.online)
                self.assertEqual(set(cell["retention"]), set(SETTINGS))
                self.assertEqual(set(cell["checkpoints"]), set(map(str, STEPS)))

    def test_tampered_input(self):
        with TemporaryDirectory() as tmp:
            from pathlib import Path
            root = Path(tmp)
            for name in ("PLAN.md", "7612.json"):
                (root/name).write_bytes((FOLDER/name).read_bytes())
            with (root/"7612.json").open("ab") as f:
                f.write(b" ")
            with self.assertRaises(ValueError):
                load(root)

    def test_baseline(self):
        self.rows["native"]["orders"]["BA"]["endpoint"] += 1
        self.rejected()

    def test_supplied(self):
        self.data["supplied"]["differences"] = 1
        self.rejected()

    def test_trace_change(self):
        self.rows["both"]["differences"] = 0
        first = self.rows["both"]["orders"]["BA"]
        first["endpoint"] = (self.data["supplied"]["orders"]["BA"]["endpoint"]+1) % (N+1)
        self.rejected()

    def test_control_and_panel(self):
        del self.rows["both_shift"]
        self.rejected()
        self.data = deepcopy(self.cells[self.seed, self.panel])
        self.data["panel"] = "fresh"
        self.rejected()

    def test_cost(self):
        self.data["lookups"] += 1
        self.rejected()
        self.data["lookups"] -= 1
        self.rows["first"]["execution_s"] = -1
        self.rejected()

    def test_range_and_pairing(self):
        for order in ORDERS:
            self.data["retention"]["both"][order]["strict"]["kept"] += 1
            self.rejected()
            self.data["retention"]["both"][order]["strict"]["kept"] -= 1
        self.rows["first"]["orders"]["AA"]["strict"] = True
        self.rejected()

    def test_paired_outputs(self):
        self.rows["both"]["ba_change"]["original"]["delta"]["tables"] = N
        self.rejected()
        d = dict(kept=2, gained=3, lost=2, neither=N-7)
        movement(d, 4, 5)
        d["neither"] -= 1
        with self.assertRaises(ValueError):
            movement(d, 4, 5)

    def test_exports(self):
        totals = {"outcomes": 360, "calls": 90, "changes": 672, "effects": 24, "predictions": 12}
        self.assertEqual(set(self.output), {k+".csv" for k in totals})
        for name, n in totals.items():
            blob = self.output[name+".csv"]
            rows = list(DictReader(StringIO(blob.decode())))
            self.assertEqual(len(rows), n)
            self.assertEqual(len(set(tuple(r.values()) for r in rows)), n)
            if name == "calls":
                self.assertEqual(sum(int(r["lookups"]) for r in rows),
                                 sum(p["lookups"] for p in self.cells.values()))
                self.assertEqual(sum(int(r["requests"]) for r in rows), 90*6*4*N)
        self.assertEqual(artifacts(dict(reversed(list(self.cells.items())))), self.output)
        with self.assertRaises(ValueError):
            artifacts({})

    def test_chart(self):
        svg = chart(self.cells)
        root = ElementTree.fromstring(svg)
        ns = "{http://www.w3.org/2000/svg}"
        self.assertIn("B then A", root.find(ns+"title").text)
        figures = [n.text for n in root.iter(ns+"text") if n.text.isdigit()]
        self.assertEqual(len(figures), 2*3*2*8*2)
        self.assertEqual(chart(dict(reversed(list(self.cells.items())))), svg)
