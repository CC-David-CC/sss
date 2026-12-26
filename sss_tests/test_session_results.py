"""Verify the public development panel and bind it to the measured checkpoints."""

import json
from pathlib import Path
import unittest

from sss.records import digest
from sss.session_lessons import SKILL, VERSION, panel, reference, choices


class SessionResults(unittest.TestCase):
    def test_panels_and_endpoint_binding(self):
        docs = Path(__file__).resolve().parents[1]/"docs"
        summary = json.loads((docs/"session-lessons/round16.json").read_text())
        lookup = json.loads((docs/"residual/t3-lookup-v1/summary.json").read_text())
        anchors = {(r["seed"], r["k"]): r for r in lookup["heldout"]}
        self.assertEqual((summary["skill"], summary["version"], summary["split"]),
                         (SKILL, VERSION, "development"))
        self.assertEqual((summary["round"], summary["forward"]), (16, 3))
        self.assertFalse(summary["weights_updated"])
        self.assertEqual(summary["plans"]["id"], digest([e.identity for e in panel()]))
        self.assertEqual(summary["choice"]["id"], digest(choices()))
        self.assertEqual((len(panel()), sum(reference(e) == "-" for e in panel())), (12, 4))
        self.assertEqual(len(choices()), 32)
        self.assertEqual(len(summary["runs"]), 6)
        self.assertEqual({(r["seed"], r["k"]) for r in summary["runs"]}, set(anchors))
        for row in summary["runs"]:
            anchor = anchors[row["seed"], row["k"]]
            for key in ("candidate", "checkpoint"):
                self.assertEqual(row[key], anchor[key])
            plans, choice = row["plans"], row["choice"]
            self.assertEqual(plans["passed"], plans["extract"] + plans["abstain"])
            self.assertEqual(plans["passed"], sum(plans["by_gate"].values()))
            self.assertEqual(plans["passed"], 0)
            self.assertEqual(choice, dict(passed=16, both_verdicts=0,
                                          both_orders_and_verdicts=0, ties=0))
