"""Small CPU fixtures restricted to practice tables. No study checkpoints."""

from copy import deepcopy
from importlib.util import find_spec
import unittest


@unittest.skipUnless(find_spec("torch") is not None, "optional torch adapter")
class OperationAdapter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import torch
        from sss.suites.ascii_school.reader_substeps import panels
        from sss_integration.reader_compose import Composer
        from sss_integration.reader_compose_eval import prepare, evaluate

        cls.addClassCleanup(torch.set_num_threads, torch.get_num_threads())
        cls.addClassCleanup(torch.set_rng_state, torch.get_rng_state())
        torch.set_num_threads(1)
        torch.manual_seed(107)
        cls.net = Composer(True, 32, 64, 4, 8).eval()
        cls.pairs = panels()["practice"][:1]
        data = prepare({"fixture": cls.pairs}, False)
        cls.panel = data["fixture"]
        cls.reference = evaluate(cls.net, data, "cpu", trace_dependency=True)["fixture"]

    def test_match_all_shared_cells(self):
        import torch
        from sss_integration import reader_operation as operation
        from sss_integration.reader_route_exchange import diagnostic as old
        from tools.residual.reader_operation import verify_panel
        start = operation.identity(self.net)
        args = self.net, self.panel, self.pairs, "cpu", self.reference
        ref = old(*args)
        report = operation.diagnostic(*args)
        self.assertEqual(operation.identity(self.net), start)
        self.assertTrue(all(p.grad is None for p in self.net.parameters()))
        self.assertFalse(any("packets" in vars(layer) for layer in self.net.layers))
        self.assertEqual((report["calls"], len(report["cells"]), len(report["changes"])), (96, 27, 54))
        report.update(native="fixture", replay_s=0.1, operation_s=sum(report["seconds"].values())+0.1)
        ref["native"] = "fixture"
        verify_panel(report, ref, 12)
        wrong = deepcopy(report)
        wrong["cells"]["repeat_free_any"]["BA"]["margin"] += 1
        with self.assertRaisesRegex(ValueError, "Shared exchange"):
            verify_panel(wrong, ref, 12)
        self.assertFalse(torch.is_inference_mode_enabled())

    def test_other_operation_uses_correct_key(self):
        import torch
        from sss.suites.ascii_school.reader_compose import Request
        from sss.suites.ascii_school.reader_route_exchange import donors
        from sss_integration.reader_operation import restrictions
        masks, _, opposite = restrictions(self.pairs, self.panel[0])
        calls, _ = donors(self.pairs)
        for i, q in enumerate(calls):
            other = Request(q.table, q.key, (q.ops[0], 1-q.ops[1]))
            self.assertEqual(other.answer(), int(opposite[i]))
            self.assertNotEqual(q.answer(), other.answer())
            self.assertEqual(masks["correct", "other"][i].nonzero().item(), other.trace()[1])
            self.assertEqual(masks["correct", "asked"][i].nonzero().item(), q.trace()[1])
        for key in ("free", "correct", "swapped"):
            a, b = masks[key, "asked"], masks[key, "other"]
            self.assertTrue(torch.equal(a | b, masks[key, "any"]))
            self.assertFalse((a & b).any())

    def test_follow_requires_stop_and_original(self):
        import torch
        from sss_integration.reader_operation import STOP, followed_other
        predicted = torch.tensor([[5, STOP], [4, STOP], [3, STOP-1], [2, STOP]])
        other = torch.tensor([5, 7, 3, 2])
        self.assertEqual(followed_other(predicted, other, torch.tensor([0, 1, 2])), 1)
