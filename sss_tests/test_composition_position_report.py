from copy import deepcopy
import json
from unittest import TestCase
from xml.etree import ElementTree

from tools.residual.learned import position_report as report


class FrozenPosition(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grid = report.load()
        cls.rows = json.loads((report.FOLDER/"policy.json").read_bytes())
        cls.meta = json.loads((report.FOLDER.parent/"E2-POLICIES/scores.json").read_bytes())

    def test_six_frozen_readings(self):
        self.assertEqual(set(self.grid), set(report.GRID))
        for stamp, modes in self.grid.items():
            for name, cell in modes.items():
                requested = cell["orders"]
                with self.subTest(stamp=stamp, mode=name):
                    solved = 4 if stamp == (7614, 9216) else 12
                    expected = {"native": {"AB": 12}, "first": {"BB": 12}, "second": {"AA": 12},
                                "both": ({"BA": 4, "BB": 8} if solved == 4 else {"BA": 12}),
                                "reverse": {"AB": 12}, "equal": {"AB": 12}}
                    self.assertEqual(requested["BA"]["relations"], expected[name])
                    self.assertEqual(requested["BA"]["both"], solved if name == "both" else 0)
                    practiced = [requested[o]["both"] for o in ("AA", "AB", "BB")]
                    self.assertEqual(practiced, [12, 0 if name == "reverse" else 12, 12])

    def test_matched_instruction_edits(self):
        for stamp, modes in self.grid.items():
            for name, cell in modes.items():
                right = [x["correct"] for x in cell["edits"]]
                expected = {"native": [12, 12], "first": [24, 12], "second": [12, 24],
                            "both": [24, 16 if stamp == (7614, 9216) else 24],
                            "reverse": [0, 0], "equal": [12, 12]}
                self.assertEqual(right, expected[name])

    def test_block_repeated_or_changed(self):
        for key, wrong in (("model", "0"*64), ("step", 0), ("seed", 7613)):
            changed = deepcopy(self.rows)
            changed["results"][0][key] = wrong
            with self.assertRaises(ValueError):
                report.verify(changed, self.meta)
        changed = deepcopy(self.rows)
        changed["results"] += [changed["results"][0]]
        with self.assertRaises(ValueError):
            report.verify(changed, self.meta)

    def test_block_bad_margins_or_counts(self):
        for key, wrong in (("margin", [float("nan"), 1]), ("ties", [[1]*4]*2), ("gained", 0),
                           ("fields", [[12]*4, [0]*4]), ("slot_mass", [.5, .5]),
                           ("relations", {"AB": 12}), ("eligible", 11)):
            with self.subTest(key=key):
                changed = deepcopy(self.rows)
                changed["results"][0]["modes"]["both"]["orders"]["BA"][key] = wrong
                with self.assertRaises(ValueError):
                    report.verify(changed, self.meta)

    def test_figure(self):
        src = report.chart(self.grid)
        self.assertEqual(ElementTree.fromstring(src).attrib["viewBox"], "0 0 1096 940")
        self.assertEqual(src, (report.FOLDER/"positions.svg").read_bytes())
