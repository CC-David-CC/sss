import json
import unittest
from copy import deepcopy
from pathlib import Path

from sss.suites.ascii_school.depth_review import validate
from sss.suites.ascii_school.triage import ordered, review


class TriageTest(unittest.TestCase):
    def test_order(self):
        data = review(Path(__file__).parents[1])
        self.assertEqual(data["coverage"]["groups"], 21)
        self.assertEqual({*range(1, 87), *range(92, 101)}, {r["id"] for r in data["rows"]})
        self.assertEqual([r["wave"] for r in data["rows"][:3]], ["Replay"] * 3)
        self.assertEqual(data["coverage"]["cpu_rows"], 18)
        self.assertEqual(
            [s["best_training"]["adam"] for s in data["directions"]], [0.25, 1.0, 0.25]
        )
        self.assertEqual(
            sum(t["blocked"] for t in data["projection"][-1]["trace"]), 54504
        )
        with self.assertRaises(ValueError):
            ordered(data["rows"][:-1])
        with self.assertRaises(ValueError):
            ordered(data["rows"] + [data["rows"][0]])

    def test_measured_depth(self):
        data = json.loads(
            (
                Path(__file__).parents[1] / "docs/residual/fixture-v1/p4.json"
            ).read_bytes()
        )
        self.assertEqual(
            [r["rounds"][-1]["exact"] for r in validate(data)],
            [27, 0, 25, 28, 0, 22, 26, 0, 22],
        )
        for partial in (data[:-1], data[:-1] + [data[0]]):
            with self.assertRaises(ValueError):
                validate(partial)
        for path, value in [
            (("rounds", 1, "paired"), "0" * 64),
            (("rounds", 1, "lost"), -1),
            (("rounds", 0, "fresh"), 169),
            (("transfer", "probes", 1, "chains", "16", "total"), 4),
            (("transfer", "parent"), "1" * 64),
            (("depth", "physical"), 9),
        ]:
            corrupt = deepcopy(data)
            row = corrupt[0]
            for key in path[:-1]:
                row = row[key]
            row[path[-1]] = value
            with self.subTest(path=path), self.assertRaises(ValueError):
                validate(corrupt)
