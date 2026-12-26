from hashlib import sha256
import json
import math
from pathlib import Path
import unittest

from sss.suites.ascii_school.dnpa_binding import SEEDS, STEPS
from sss.suites.ascii_school.dnpa_memory import ARMS


class DriftEvidence(unittest.TestCase):
    def test_matches_frozen_trajectories(self):
        root = Path(__file__).resolve().parents[1] / "docs/residual"
        data = (root / "dnpa-v8-drift/drift.json").read_bytes()
        self.assertEqual(sha256(data).hexdigest(),
                         "699080c2ea5f3f55adb5d677ff5c198faa1d6367cb830356d80e30e36799ec51")
        drift = json.loads(data)
        v8 = json.loads((root / "dnpa-v8/summary.json").read_bytes())
        self.assertEqual(drift["panels"], v8["calibration"]["panels"])
        train = {(r["seed"], r["arm"], r["training"]["step"]): r["training"]
                 for r in map(json.loads, (root / "dnpa-v8/curves.jsonl").read_text().splitlines())}
        self.assertEqual(set(drift["results"]), set(map(str, SEEDS)))
        for seed, block in drift["results"].items():
            self.assertEqual(set(block), set(ARMS))
            for arm, checks in block.items():
                self.assertEqual([x["step"] for x in checks], list(STEPS[1:]))
                for x in checks:
                    parent = train[int(seed), arm, x["step"]]
                    for k in ("model", "predictor"):
                        self.assertEqual(x[k], parent[k])
                    for key in ("write", "final"):
                        self.assertTrue(0 <= x["rank"][key] <= 128)
                    for name in ("moves", "drift"):
                        self.assertEqual(set(x[name]), {"exact", "chunk"})
                        for ref, values in x[name].items():
                            for m in values.values():
                                if arm == ref:
                                    self.assertEqual(m["distance"], 0)
                                a, b = m["norm"], m["reference"]
                                if m["cosine"] is None:
                                    self.assertEqual(a*b, 0.)
                                else:
                                    self.assertAlmostEqual(m["cosine"], max(-1., min(1., m["cosine"])))
                                delta = a*a+b*b-2*a*b*(m["cosine"] or 0)
                                self.assertTrue(math.isclose(m["distance"]**2, delta,
                                                             abs_tol=1e-7, rel_tol=1e-7))
