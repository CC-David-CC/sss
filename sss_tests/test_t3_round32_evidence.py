from copy import deepcopy
from pathlib import Path
import unittest
from xml.etree import ElementTree

from sss.records import file_sha256
from tools.residual.t3_round32 import read, verify
from tools.residual.t3_trajectory import render

ROOT = Path(__file__).resolve().parents[1] / "docs/residual/t3-r32"


class ContinuationEvidence(unittest.TestCase):
    def test_fixed_endpoints(self):
        self.assertEqual(file_sha256(ROOT / "r32.json"), "c971ba3806a63ad526df2347859adb54b6f74eb5b3c90ce95617d28bb7763eea")
        block = verify(read(ROOT / "r32.json"))
        self.assertEqual([r["rounds"][-1]["exact"] for r in block["runs"]], [7, 142, 25, 194, 19, 171])
        self.assertEqual([r["choice"]["passed"] for r in block["runs"]], [16, 14, 16, 15, 16, 16])
        self.assertEqual([r["choice"]["both_verdicts"] for r in block["runs"]], [0, 4, 0, 0, 0, 0])
        for r in block["runs"]:
            self.assertEqual(r["choice"]["both_orders_and_verdicts"], 0)
            self.assertEqual(r["plans"]["passed"], 0)
            for panel in r["lookup"]["results"].values():
                for p in panel["passes"]:
                    self.assertEqual(p["correct"]+sum(e["correct"] for e in p["edits"].values()), 0)
        for key in ("plans", "choice", "lookup"):
            changed = deepcopy(block)
            changed["runs"][0][key]["round"] = 16
            with self.assertRaises(ValueError):
                verify(changed)
        altered = deepcopy(block)
        altered["runs"][1]["rounds"][0]["paired"] = "changed"
        with self.assertRaises(ValueError):
            verify(altered)
        chart = render(block)
        self.assertEqual((ROOT / "trajectories.svg").read_text(), chart)
        self.assertEqual(len(ElementTree.fromstring(chart).findall(".//{*}polyline")), 48)
