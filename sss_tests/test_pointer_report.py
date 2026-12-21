from pathlib import Path
import unittest
from sss.suites.ascii_school.residual_report import read
from sss.suites.ascii_school.pointer_report import validate_measure


class Reports(unittest.TestCase):
    def test_real_scores(self):
        data = read(
            Path(__file__).resolve().parents[1]
            / "docs/residual/fixture-v1/learned-loops.json"
        )
        counts = 0
        for name, g in data["arms"].items():
            for i, r in enumerate(g["rows"], 1):
                self.assertEqual(r["round"], i)
                for split in ("fixed", "new"):
                    for m, v in r[split].items():
                        validate_measure(v, m, 1 if m == "one" else 3)
                        counts += 1
        self.assertEqual(counts, 14 * data["audits"][-1]["round"])
        a = data["arms"]["full3"]["rows"][11]["new"]["adaptive"]
        self.assertEqual(a["net_points"], -4)
        for k in ("net_points", "on_time", "passes"):
            with self.assertRaises(ValueError):
                validate_measure({**a, k: a[k] + 1}, "adaptive", 3)
        for r in data["audits"]:
            if "transfer" in r:
                self.assertEqual(len(r["transfer"]), 45)
                for c in r["transfer"]:
                    if c["limit"] == 3 and c["hops"] > 3:
                        self.assertEqual(c["on_time"], 0)
