import json
import unittest
from copy import deepcopy

from sss.records import file_sha256
from tools.residual.structured_execution import ROOT, audit, frozen, sources, training


class ExecutionComparison(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = ROOT/"execution1.json"
        cls.data = json.loads(cls.path.read_bytes())

    def test_three_loaders_and_two_readers(self):
        self.assertEqual(file_sha256(self.path), "fe42bf529cab0917667b543d4332125f77f6e8ed7badbb393e9f6b641039f49e")
        result = audit(self.data)
        self.assertTrue(result["anchors"])
        self.assertEqual(result["differences"], [])
        self.assertEqual(result["counts"], [(48, 48), (0, 0)])
        for k in ("repeat", "new"):
            r = self.data[k]
            self.assertEqual(r["small"], r["large"])
            for name in ("helper", "native", "symbol"):
                self.assertEqual(r["difference"][name]["maximum"], [0.]*4)
            self.assertGreater(r["difference"]["stop"]["maximum"], 0.)
            self.assertEqual(r["difference"]["stop"]["changed"], 0)
            self.assertEqual(r["small"]["helper"], [384]*4)

    def test_optimizer_change_is_detected(self):
        row = deepcopy(self.data["training"])
        initial = {c["seed"]: c["arms"]["indexed"]["initial"] for c in row["cells"]}
        row["cells"][0]["arms"]["packed"]["rows"][0]["moments"] = "ff"*32
        self.assertEqual(training(row, initial), [(7310, 7310, "packed")])
        row["cells"][0]["arms"]["replay"]["rows"][1]["model"] = "fe"*32
        with self.assertRaises(ValueError):
            training(row, initial)

    def test_changed_scores_or_provenance(self):
        ref = sources(1)[0]
        for change in (dict(gained=49), dict(mode="new"), dict(replay=False)):
            row = dict(self.data["repeat"], **change)
            with self.assertRaises(ValueError):
                frozen(row, ref)
        row = deepcopy(self.data["repeat"])
        row["difference"]["symbol"]["maximum"][-1] = 0.
        row["difference"]["symbol"]["changed"][-1] = 1
        with self.assertRaises(ValueError):
            frozen(row, ref)
