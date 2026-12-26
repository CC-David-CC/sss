"""Verify the public development panel and bind it to the measured checkpoints."""

import json
from pathlib import Path
import unittest

from sss.records import digest
from sss.session_lessons import SKILL, VERSION, panel, reference, choices


# Middle-window candidates and file hashes from the three completed
# training records and their independently verified checkpoint sidecars.
MIDDLE = [
    (5211, "2a3e98d21b37e0f55a722c150ea480399a6c2bef9f2c0ce3947003155f5f55c5",
     "e0837f64c20c243d8cb0de443bfac47ec27058932faed7c98c88ccb75b73f7fb"),
    (5212, "113619e9c39c478be3d2ed2591f167ae8f468337675315fbe156800fb72ad420",
     "d0c8c21ffcdb0a396a1c37b1a3fa332c6e8b28c198def12da8edbef629fa34d7"),
    (5213, "ae9be336a2d46e260e69d7ad3688260b478a90eed42ee45ae3991444a99a8e90",
     "a39dbd574489bf05734f79ca4878c5824fac5a53dcf236d01c5e88942521b4c1"),
]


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
        anchors.update({(seed, 2): dict(candidate=m, checkpoint=c) for seed, m, c in MIDDLE})
        self.assertEqual(len(summary["runs"]), 9)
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
