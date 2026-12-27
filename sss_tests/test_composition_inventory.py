"""Synthetic controller identities. No confirmation examples or reader calls."""

import copy
import json
import unittest

from sss.records import digest
from sss.suites.ascii_school.learned.curriculum import MODES, READINGS
from tools.residual.learned.inventory import ROOT, budget, inventory, registered


def fake_receipts():
    lock = json.loads((ROOT/"controller.json").read_bytes())
    parents = json.loads((ROOT/"parents.json").read_bytes())[18:]
    runs = {}
    for entry in parents:
        seed = entry["seed"]
        meta = lock["seeds"][str(seed)]
        for arm in MODES:
            models = {str(step): dict(model=digest([arm, seed, step]), code=lock["source_digest"],
                                      pin=digest(["save", arm, seed, step])) for step in READINGS}
            models["0"]["model"] = meta["initial_model"]
            parent = entry["checkpoint"]
            if arm == "curriculum":
                origin = runs[f"{seed}-balanced"]["models"]["12288"]
                parent, models["0"]["model"] = origin["pin"], origin["model"]
            runs[f"{seed}-{arm}"] = dict(arm=arm, seed=seed, reader_parameters=30451712,
                                        controller_parameters=24648, parent=parent,
                                        matched_order=meta["requests_by_arm"][arm], models=models,
                                        cost=dict(presentations=98304, updates=12288))
    return runs


class ComparisonInventory(unittest.TestCase):
    def test_completeness_and_cost(self):
        rows = registered()
        self.assertEqual(sum(budget(t)["max_calls"] for t in rows), 1762560)
        self.assertEqual(sum(budget(t)["max_calls"] for t in rows if t[0] == "binary"), 221184)
        source = fake_receipts()
        dev = inventory(source)
        self.assertEqual(len(dev["requests"]), 228)
        self.assertEqual(dev["max_calls"], 6*1762560)
        self.assertNotIn("confirmation", dev)
        final = inventory(source, final=True)
        self.assertEqual(len(final["requests"]), 114)
        self.assertFalse(set(dev["requests"]) & set(final["requests"]))
        self.assertEqual(final["confirmation"]["locked_comparisons"],
                         sorted(r["config"] for r in final["requests"].values()))
        for r, row in final["requests"].items():
            self.assertEqual(digest(row["identity"]), r)

    def test_keep_controls_missing_seeds_and_refuse_drift(self):
        refs = inventory({})
        self.assertEqual(len(refs["requests"]), 36)
        self.assertEqual(len(refs["incomplete"]), 12)
        with self.assertRaises(ValueError):
            inventory({}, final=True)
        cases = fake_receipts()
        for key in ("code", "pin", "model"):
            attempted = copy.deepcopy(cases)
            attempted["7612-binary"]["models"]["0"][key] = "different"
            with self.assertRaises(ValueError):
                inventory(attempted)
        for arm in MODES:
            for key in ("matched_order", "parent", "controller_parameters"):
                attempted = copy.deepcopy(cases)
                attempted[f"7614-{arm}"][key] = digest("wrong")
                with self.assertRaises(ValueError):
                    inventory(attempted)
        a = inventory({"7612-binary": cases["7612-binary"]})
        self.assertEqual(len(a["requests"]), 40)
        self.assertTrue(set(a["requests"]).issuperset(refs["requests"]))
