"""Same-start diagnostics with synthetic outputs only."""

from importlib.util import find_spec
import unittest


@unittest.skipUnless(find_spec("torch"), "optional torch adapter")
class KeyPaths(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import torch
        from sss.suites.ascii_school.reader_substeps import panels
        from sss_integration.reader_key_paths import bind
        from sss_integration.reader_substeps_eval import prepare_tests
        cls.addClassCleanup(torch.set_num_threads, torch.get_num_threads())
        torch.set_num_threads(1)
        cls.data = panels()["practice"][:1]
        a, b = prepare_tests({"practice": cls.data})
        cls.single, cls.composed = a["practice"], b["practice"]
        (cls.right, cls.wrong), cls.links = bind(cls.data, cls.single, cls.composed)

    def setUp(self):
        from sss.suites.ascii_school.structured_teaching import PAYLOAD
        self.value = self.single[0][2].clone()
        key = self.value.clone()
        key[:, 0] -= PAYLOAD
        self.decoded = {mode: dict(rank=rows, full=key.clone(), keys=key.clone())
                        for mode, rows in (("self", self.right), ("row", self.right), ("wrong", self.wrong))}

    def score(self):
        from sss_integration.reader_key_paths import paths
        return paths(self.single, self.composed, self.links, self.value, self.decoded)

    def test_all_four_programs_and_wrong_input(self):
        results, masks = self.score()
        self.assertEqual(set(results), {"AA", "AB", "BA", "BB"})
        for name, item in results.items():
            self.assertEqual(item["joint"]["self"][15], 12)
            self.assertEqual(item["joint"]["wrong"][7], 12)
            for mode in ("swap", "toggled"):
                row = item["arms"][mode]
                self.assertEqual((row["valid"], row["follows_swap"], row["exact"]), (12, 12, 0))
            for mode in ("value", "self_full", "self_keys", "true"):
                self.assertEqual(masks[name][mode]["strict"], [1]*12)
                edits = item["arms"][mode]["edits"]
                self.assertEqual(set(edits), {"key", "order", "first", "second", "alternative"})
                for edit, record in edits.items():
                    self.assertEqual(record["path_both"], 12)
                    self.assertEqual(record["accepted_flips"], 0 if edit in ("order", "alternative") else 12)

    def test_no_credit_with_failed_stop_or_illegal_symbol(self):
        left = self.links[0][self.composed[1]["omitted"][1][0, 0]]
        self.decoded["self"]["keys"][left, 1] = 0
        self.decoded["self"]["full"][left, 0] = 14
        results, masks = self.score()
        ba = results["BA"]
        self.assertEqual(ba["joint"]["self"][13], 1)
        for mode in ("self_full", "self_keys", "toggled"):
            self.assertEqual(ba["arms"][mode]["valid"], 11)
            self.assertEqual(masks["BA"][mode]["original"][0], 0)
        self.assertEqual(ba["changes"]["self_keys_to_row_keys"]["original"],
                         dict(kept=11, gained=1, lost=0))

    def test_unchanged_free_caller_and_toggle_after_acceptance(self):
        from sss.suites.ascii_school.structured_teaching import ASK
        from sss_integration.reader_substeps_eval import paths as reference
        starts = self.composed[1]["omitted"][1][:3, 0]
        i, j, k = self.links[0][starts]
        full = self.decoded["self"]["full"]
        full[i, 0] = 14
        full[j, 1] = 0
        full[k, 0] ^= 1
        self.decoded["self"]["keys"][k, 0] ^= 1
        self.value[i, 1] = 0
        result, masks = self.score()
        for prompt, mode in ((ASK, "value"), (30, "self_full")):
            expected = reference(self.single, self.composed, {ASK: self.value, 30: full}, prompt)
            old = expected["free"]["omitted"]
            self.assertEqual(masks["BA"][mode]["strict"], old["groups"])
            for field in ("exact", "first", "valid", "both", "strict", "common"):
                self.assertEqual(result["BA"]["arms"][mode][field], old[field])
        self.assertEqual(masks["BA"]["self_keys"]["original"][2], 0)
        self.assertEqual(masks["BA"]["toggled"]["original"][2], 1)

    def test_wrong_bridge_can_still_get_final_answer(self):
        start = self.composed[1]["omitted"][1][0, 0]
        left, _, true, swap = (x[start] for x in self.links)
        self.decoded["self"]["keys"][left, 0] ^= 1
        self.value[swap] = self.value[true]
        results, masks = self.score()
        row = results["BA"]["arms"]["self_keys"]
        self.assertEqual((row["exact"], row["both"], row["final_only"]), (11, 10, 1))
        self.assertEqual(masks["BA"]["self_keys"]["original"][0], 0)

    def test_reordered_edit_and_binding_failure(self):
        from sss_integration.reader_key_paths import bind
        names, idx = self.composed[1]["omitted"]
        i = self.links[0][idx[0, names.index("order")]]
        self.decoded["self"]["keys"][i, 0] ^= 1
        results, masks = self.score()
        self.assertEqual(sum(masks["BA"]["self_keys"]["original"]), 12)
        self.assertEqual(sum(masks["BA"]["self_keys"]["strict"]), 11)
        order = results["BA"]["arms"]["self_keys"]["edits"]["order"]
        self.assertEqual((order["accepted_flips"], order["path_both"]), (1, 11))
        with self.assertRaises(ValueError):
            bind([self.data[0][::-1]], self.single, self.composed)
