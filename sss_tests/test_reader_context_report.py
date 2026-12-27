from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET

from sss.records import file_sha256
from tools.residual.reader_context_report import cohort, render

ROOT = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/substeps"


class ContextEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = ROOT/"ctx-rtx-96"/"7612.json"
        cls.row = json.loads(cls.path.read_text())

    def test_pinned_pilot_and_all_published(self):
        self.assertEqual(file_sha256(self.path), "9bf6d5342c8ae02410a373209c209a9c32d8421f2bffad1bd31b42483dec1f58")
        for folder in sorted(ROOT.glob("ctx-*")):
            if folder.is_dir():
                with self.subTest(name=folder.name):
                    render(folder, True)
                    ET.parse(folder/"context.svg")
        self.assertIn("Missing seeds 7613, 7614.", (self.path.parent/"README.md").read_text())

    def test_immutable_publication(self):
        with TemporaryDirectory() as d:
            out = Path(d)
            (out/self.path.name).write_bytes(self.path.read_bytes())
            render(out)
            with self.assertRaises(ValueError):
                render(out)
            render(out, True)
            (out/"README.md").write_text("wrong")
            with self.assertRaises(ValueError):
                render(out, True)

    def test_missing_or_confounded(self):
        for key, value in (("order", "00"*32), ("inputs", {}), ("hardware", "<bad>"),
                           ("steps", 288), ("results", self.row["results"][:-1])):
            with self.subTest(key=key), self.assertRaises(ValueError):
                cohort([{**self.row, key: value}])
        for key, value in (("initial", "00"*32), ("train_s", 0), ("arm", "open4"),
                           ("peak_allocated_B", 10**13), ("inputs_per_s", 0)):
            other = deepcopy(self.row)
            other["results"][0][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                cohort([other])
        for pair in ([], [self.row, self.row], [self.row, {**self.row, "hardware": "other"}],
                     [self.row, {**self.row, "steps": 288}]):
            with self.assertRaises(ValueError):
                cohort(pair)

    def test_contradictory_counts_or_private_columns(self):
        paths = [("pairs", "none->key", "kept"), ("probes", "none", "stop"),
                 ("probes", "related7", "truth_mass"), ("gained",), ("objective",),
                 ("raw",)]
        for path in paths:
            other = deepcopy(self.row)
            d = other["results"][-1]["readings"][-1]
            for k in path[:-1]:
                d = d[k]
            d[path[-1]] = 1000
            with self.subTest(name=path), self.assertRaises(ValueError):
                cohort([other])
