"""Small CPU packet reader on one practice table and its reordering."""

from copy import deepcopy
from importlib.util import find_spec
import json
import unittest


@unittest.skipUnless(find_spec("torch"), "optional torch adapter")
class KeyPanel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import torch
        from sss.suites.ascii_school.reader_substeps import panels
        from sss_integration.reader_compose import Composer
        from sss_integration.reader_substeps_eval import prepare_tests, probe
        cls.addClassCleanup(torch.set_num_threads, torch.get_num_threads())
        cls.addClassCleanup(torch.set_rng_state, torch.get_rng_state())
        torch.set_num_threads(1)
        torch.manual_seed(31)
        cls.net = Composer(True, 32, 64, 4, 8).eval()
        cls.data = panels()["practice"][:1]
        prepared = prepare_tests({"practice": cls.data})
        cls.expected = probe(cls.net, prepared, "cpu", True)["practice"]
        cls.single, cls.composed = [p["practice"] for p in prepared]

    def test_closed_loop(self):
        from sss_integration.dnpa_probe import identity
        from sss_integration.reader_key_panel import diagnose
        before = identity(self.net)
        result, masks = diagnose(self.net, "cpu", self.data, self.single, self.composed, self.expected)
        self.assertEqual(identity(self.net), before)
        self.assertEqual(json.loads(json.dumps(result, allow_nan=False)), result)
        self.assertNotIn("groups", json.dumps(result))
        self.assertEqual(set(result["programs"]), {"AA", "AB", "BA", "BB"})
        for op in ("A", "B"):
            row = result["operations"][op]
            self.assertEqual(row["row"]["row"], 12)
            self.assertEqual(row["wrong"]["row"], 0)
            self.assertEqual(row["self"]["fixed"], 1)
            self.assertEqual(row["self"]["keys"]["in_range"], 12)
            self.assertEqual(row["value"]["exact"], result["programs"][op+"A"]["arms"]["value"]["first"])
        for p, mode in ((26, "value"), (30, "self_full")):
            old = self.expected["reuse"][str(p)]["free"]["omitted"]
            self.assertEqual(masks["BA"][mode]["strict"], old["groups"])
            self.assertEqual(result["programs"]["BA"]["arms"][mode]["path_strict"], sum(old["groups"]))

    def test_reject_saved_drift(self):
        from sss_integration.reader_key_panel import diagnose
        bad = deepcopy(self.expected)
        bad["fields"]["30"]["groups"][0] ^= 1
        with self.assertRaisesRegex(ValueError, "Single-call"):
            diagnose(self.net, "cpu", self.data, self.single, self.composed, bad)
        bad = deepcopy(self.expected)
        bad["reuse"]["26"]["free"]["omitted"]["groups"][0] ^= 1
        with self.assertRaisesRegex(ValueError, "Free BA"):
            diagnose(self.net, "cpu", self.data, self.single, self.composed, bad)
