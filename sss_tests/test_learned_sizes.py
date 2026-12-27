"""Exposure, historical controls and honest cost bounds. No model jobs."""

from collections import Counter
from copy import deepcopy
import json
import unittest

from sss.suites.ascii_school.learned.sizes import (BATCH, END, EXPOSURE, SEEDS, WIDTHS, estimate,
                                                   exposure, footprint, geometry, histories, orders)
from tools.residual.learned.size_plan import HERE, design


class ReaderSizes(unittest.TestCase):
    def test_dimensions(self):
        for size, (_, _, _, count) in WIDTHS.items():
            plan = geometry(size)
            self.assertEqual(plan["heads"]*64, plan["width"])
            self.assertEqual(plan["parameters"], count)
            state = footprint(size)
            self.assertEqual(state["weights_B"]+state["moments_B"], 12*count)
            self.assertEqual(state["resident_with_gradients_B"], 16*count)
        with self.assertRaises(ValueError):
            geometry("resized30M")

    def test_registered_exposure(self):
        shared = exposure(shared=True)
        self.assertEqual(122880, shared["physical"])
        self.assertEqual(983040, shared["presentations"])
        self.assertEqual(368640, shared["all_seeds"])
        self.assertEqual(442368, exposure(shared=False)["all_seeds"])
        self.assertEqual(BATCH, 8)
        self.assertEqual(shared["logical"], len(EXPOSURE)*END)
        with self.assertRaises(ValueError):
            exposure(shared=1)

    def test_plan_matches_all_histories(self):
        result = design()
        self.assertEqual(result["plan"]["stage"], "design")
        self.assertEqual(len(result["protocol"]), 64)
        self.assertEqual(result["plan"]["training"]["omitted"], [1, 0])
        for seed in SEEDS:
            arms = result["plan"]["histories"][str(seed)]
            self.assertEqual(arms["staged"]["prefix"], arms["p4_fields"]["prefix"])
            self.assertNotEqual(arms["staged"]["prefix"], arms["direct"]["prefix"])
            self.assertEqual(sum(len(m["reference"]) for m in arms.values()), 5)
            self.assertEqual({arm: Counter(r[0] for r in order)
                              for arm, order in orders(seed).items()}, EXPOSURE)

    def test_changed_anchors_fail(self):
        rows = json.loads((HERE/"parents.json").read_bytes())
        for key in ("order", "panels", "initial", "parameters", "checkpoint"):
            bad = deepcopy(rows)
            bad[0][key] = "changed"
            with self.assertRaises(ValueError):
                histories(bad, SEEDS[0])
        with self.assertRaises(ValueError):
            histories(rows + [rows[0]], SEEDS[0])

    def test_measured_pilot_required(self):
        size = "3M"
        synthetic = dict(size=size, geometry=geometry(size), status="VERIFIED", receipt="a"*64,
                         device="fixture", peak_B=10**8, save_B=36*10**6,
                         training={k: dict(seconds=.1, updates=10) for k in "VFC"})
        result = estimate(synthetic, size, shared=True)
        self.assertAlmostEqual(1228.8, result["train_only_seconds_per_seed"])
        with self.assertRaises(ValueError):
            estimate(synthetic, "100M", shared=True)
        for field, bad in (("peak_B", 0), ("save_B", 0), ("status", "incomplete"), ("receipt", "x")):
            with self.assertRaises(ValueError):
                estimate(dict(synthetic, **{field: bad}), size, shared=True)
        for value in (float("nan"), 0, -1):
            broken = deepcopy(synthetic)
            broken["training"]["V"]["seconds"] = value
            with self.assertRaises(ValueError):
                estimate(broken, size, shared=True)


if __name__ == "__main__":
    unittest.main()
