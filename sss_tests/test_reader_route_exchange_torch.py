"""Small CPU fixtures restricted to practice tables. No study checkpoints."""

from copy import deepcopy
from importlib.util import find_spec
import unittest


@unittest.skipUnless(find_spec("torch") is not None, "optional torch adapter")
class ExchangeAdapter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import torch
        from sss.suites.ascii_school.reader_substeps import panels
        from sss_integration.reader_compose import Composer
        from sss_integration.reader_compose_eval import prepare, evaluate

        cls.addClassCleanup(torch.set_num_threads, torch.get_num_threads())
        cls.addClassCleanup(torch.set_rng_state, torch.get_rng_state())
        torch.set_num_threads(1)
        torch.manual_seed(101)
        cls.net = Composer(True, 32, 64, 4, 8).eval()
        cls.pairs = panels()["practice"][:1]
        data = prepare({"fixture": cls.pairs}, False)
        cls.panel = data["fixture"]
        cls.reference = evaluate(cls.net, data, "cpu", trace_dependency=True)["fixture"]

    def test_all_interventions_and_cleanup(self):
        from sss_integration.reader_route_exchange import diagnostic, identity
        from tools.residual.reader_compose import check_score
        original = identity(self.net)
        result = diagnostic(self.net, self.panel, self.pairs, "cpu", self.reference)
        self.assertEqual(identity(self.net), original)
        self.assertEqual((result["calls"], len(result["cells"]), len(result["changes"])), (96, 15, 22))
        for layer in self.net.layers:
            self.assertNotIn("packets", vars(layer))
        for arm, scores in result["cells"].items():
            self.assertEqual(set(scores), {"AA", "AB", "BB", "BA"})
            for row in scores.values():
                check_score(row, 12, False)
                if arm.startswith("row_"):
                    self.assertEqual(row["first"], 12)
                if arm.startswith("wrong_"):
                    self.assertEqual(row["first"], 0)
                if arm.endswith("_swapped"):
                    self.assertEqual(row["second"], 0)
        for contrast, changes in result["changes"].items():
            a, b = contrast.split("_to_")
            for program, rows in changes.items():
                for name, item in rows.items():
                    self.assertEqual(item["kept"]+item["lost"], result["cells"][a][program][name])
                    self.assertEqual(item["kept"]+item["gained"], result["cells"][b][program][name])

    def test_no_mismatched_census_or_group_flags(self):
        from sss_integration.reader_route_exchange import aligned, diagnostic
        bank = self.panel[0]
        with self.assertRaisesRegex(ValueError, "request order"):
            aligned(self.pairs, (bank[0].roll(1, 0), *bank[1:]))
        bad = deepcopy(self.reference)
        bad["cells"]["omitted"]["groups"][0] ^= 1
        with self.assertRaisesRegex(ValueError, "Capture"):
            diagnostic(self.net, self.panel, self.pairs, "cpu", bad)

    def test_only_prompt_replaced_and_no_leaked_hooks(self):
        import torch
        from sss_integration.reader_route_exchange import exchange
        layer = self.net.layers[3]
        with self.assertRaisesRegex(ValueError, "frozen"):
            with exchange(self.net, None, None):
                pass
        with torch.inference_mode():
            weights = torch.zeros(2, 2, 4, 24)
            weights[0, :, :, 1] = 1
            weights[1, :, :, 7] = 1
            batches = []
            for j, pos in enumerate((1, 7)):
                args = [torch.randn(2, 4, 99+j, 8) for _ in range(3)]
                batches.append((args, layer.packets(*args, 24), pos))
            with exchange(self.net, weights, None):
                for args, (old, _, v), pos in batches:
                    new, _, values = layer.packets(*args, 24)
                    self.assertTrue(torch.equal(v, values))
                    self.assertTrue(torch.equal(new[:, :, 98], v[:, :, pos]))
                    self.assertTrue(torch.equal(new[:, :, :98], old[:, :, :98]))
                    self.assertTrue(torch.equal(new[:, :, 99:], old[:, :, 99:]))
            with self.assertRaisesRegex(ValueError, "generation order"):
                with exchange(self.net, weights, None):
                    layer.packets(*batches[1][0], 24)
        self.assertNotIn("packets", vars(layer))

    def test_paired_audit_rejects_impossible_reports(self):
        from sss_integration.reader_route_exchange import diagnostic
        from tools.residual.reader_route_exchange import effects, verify_panel
        from tools.residual.reader_route_overlap import diagnosis
        rows = diagnostic(self.net, self.panel, self.pairs, "cpu", self.reference)
        verify_panel(rows, self.reference, 12)
        comparisons = [diagnosis(rows, e) for e in effects(rows["cells"])]
        self.assertEqual(len(comparisons), 7)
        for item in comparisons:
            self.assertEqual(item["n"], 12)
            self.assertLessEqual(item["only_max"], item["ba_exact"])
            self.assertEqual(item["wrong_operation"] is None, item["target"].endswith("_free"))
            if item["target"] == "row_correct":
                self.assertEqual(item["wrong_operation"]+item["both_ranked_without_answer"]
                                 +rows["cells"]["row_correct"]["BA"]["exact_joint"], 12)
        bad = deepcopy(rows)
        bad["cells"]["wrong_free"]["BA"]["first"] = 1
        with self.assertRaises(ValueError):
            verify_panel(bad, self.reference, 12)
        bad = deepcopy(rows)
        bad["changes"]["self_free_to_repeat_free"]["AB"]["exact"]["kept"] += 1
        with self.assertRaisesRegex(ValueError, "transition"):
            verify_panel(bad, self.reference, 12)
        bad = deepcopy(rows)
        bad["cells"]["shift_free"]["AA"]["edits"]["second"]["flips"] ^= 1
        with self.assertRaises(ValueError):
            verify_panel(bad, self.reference, 12)
        bad = deepcopy(rows)
        del bad["cells"]["repeat_correct"]
        with self.assertRaisesRegex(ValueError, "Missing cell"):
            verify_panel(bad, self.reference, 12)
