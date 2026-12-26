import json
import unittest

from tools.residual.engram_reuse import HERE, budget, validate


class ConditionalMemory(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((HERE / "scores.json").read_text())

    def test_both_architectures_and_both_schedules(self):
        self.assertEqual(len(validate(self.data)), 4)

    def test_reject_partial_or_unequal(self):
        del self.data["packet"]["arms"]["wrong_BF16"]
        with self.assertRaisesRegex(ValueError, "control"):
            validate(self.data)

    def test_bad_horizon(self):
        self.data["sequence"]["arms"]["state"][-1]["updates"] = 144
        with self.assertRaisesRegex(ValueError, "budget"):
            validate(self.data)

    def test_changed_validation(self):
        self.data["wide-packet"]["native"]["story"][0] += 1
        with self.assertRaisesRegex(ValueError, "baseline"):
            validate(self.data)

    def test_budget(self):
        qwen = budget(20_480.458752, 1)
        self.assertAlmostEqual(qwen["iq4_nl_gb"], 11.520258048)
        self.assertAlmostEqual(qwen["bf16_gb"], 40.960917504)
        self.assertAlmostEqual(budget(120, 10, byte_rate=4, epochs=2)["source_gb"], 2.4)
        for v in (0, -1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                budget(30, v)
