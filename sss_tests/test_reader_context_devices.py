from copy import deepcopy
import unittest

from tools.residual.reader_context_devices import ROOT, compare, read, report


class ContextDevices(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a = read("ctx-rtx-1152")
        cls.b = read("ctx-pro-1152")
        cls.partial = read("ctx-pro-1152-pair")

    def test_receipt_and_shared_seeds(self):
        self.assertEqual((ROOT/"CONTEXT-DEVICES.md").read_text(), report())
        self.assertEqual(len(self.a), 3)
        self.assertEqual(len(self.b), 3)
        self.assertEqual(self.partial, self.b[:2])
        self.assertIn("Missing pairs 7614.", compare(self.a, self.partial))
        self.assertNotIn("|7614|", compare(self.a, self.partial))
        for records in (self.a, self.b):
            for entry in records:
                items = {r["arm"]: r for r in entry["results"]}
                self.assertEqual(items["single"]["final"], items["masked8"]["final"])

    def test_matched_start_and_runtime(self):
        with self.assertRaises(ValueError):
            compare(self.a, self.a)
        with self.assertRaises(ValueError):
            compare(self.a[1:], self.b[:1])
        alt = deepcopy(self.b)
        for item in alt[0]["results"]:
            item["initial"] = "00"*32
        with self.assertRaises(ValueError):
            compare(self.a, alt)
