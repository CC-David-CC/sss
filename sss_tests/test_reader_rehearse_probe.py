"""Test conditional rewriting on practice-only tables and matched fictitious outputs."""

from importlib.util import find_spec
import unittest

from sss.suites.ascii_school.reader_compose import training
from sss.suites.ascii_school.reader_rehearse import SPLITS
from sss.suites.ascii_school.reader_substeps import panels


@unittest.skipUnless(find_spec("torch"), "optional torch adapter")
class Probe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import torch
        from sss_integration.reader_compose import encode
        from sss_integration.reader_sustain_probe import aligned
        from sss_integration.reader_switch_probe import prepare_sample
        cls.addClassCleanup(torch.set_num_threads, torch.get_num_threads())
        cls.addClassCleanup(torch.set_rng_state, torch.get_rng_state())
        torch.set_num_threads(1)
        data = panels()
        sample = {s: data["practice"][8+8*i:16+8*i] for i, s in enumerate(SPLITS)}
        cls.inputs = {s: (row, aligned(row[-1])) for s, row in prepare_sample(sample).items()}
        cls.fit = encode(training(data)[:288], "cpu")

    def test_each_view_uses_only_its_instructions(self):
        import torch
        from sss_integration.reader_rehearse_probe import rewrite
        from tools.residual.reader_key_verify import EDITS
        x, op, _, _, groups = self.inputs["fresh"][1]
        before = x.clone(), op.clone()
        other, second = rewrite(x, op)
        self.assertTrue(torch.equal(x, before[0]) and torch.equal(op, before[1]))
        # The alternative keeps the answer by changing both first instruction and key.
        rewrite_views = {"BA": {"original", "key", "order"}, "AA": {"first", "alternative"},
                         "BB": {"second"}, "AB": set()}
        for program, changed in rewrite_views.items():
            for j, name in enumerate(("original", *EDITS)):
                ids = groups[program][:, j]
                expected = x[ids].clone()
                if name in changed:
                    expected[:, 1] = 12
                    for col in range(3, 98, 4):
                        expected[:, col] = 25-expected[:, col]
                self.assertTrue(torch.equal(expected, other[ids]), (program, name))
                self.assertTrue(torch.equal(25-op[ids] if name in changed else op[ids], second[ids]))

    def test_gains_losses_and_rows(self):
        from sss_integration.reader_rehearse_probe import assistance
        _, _, y, loc, groups = self.inputs["fresh"][1]
        ids = groups["BA"]
        answer, rank = y[ids], loc[ids]
        direct, assisted = answer.clone(), answer.clone()
        old, new = rank.clone(), rank.clone()
        direct[:3, 0, 1] = -1
        assisted[2:4, 0, 0] = -1
        assisted[4, 1, 0] = -1
        old[0:4, 0, 1] = -1
        new[5, 0, 0] = -1
        item = assistance((direct, old), (assisted, new), answer, rank)
        self.assertEqual(item["direct_rows_and_exact"], 92)
        r = item["to_ab"]
        self.assertEqual((r["exact"], r["strict"], r["rows_and_exact"]), (94, 93, 93))
        self.assertEqual(r["paired"]["exact"], dict(kept=92, lost=1, gained=2))
        self.assertEqual(r["paired"]["strict"], dict(kept=91, lost=2, gained=2))
        with self.assertRaises(ValueError):
            assistance((direct, old), (assisted, new[:-1]), answer, rank)

    def test_original_native_readings_unchanged(self):
        from sss_integration.reader_rehearse_probe import observe
        from sss_integration.reader_substeps import initialized
        from sss_integration.reader_sustain_probe import observe as earlier
        net, opt = initialized(7612, True, "cpu", True)
        args = net, opt, self.inputs, self.fit, "cpu", {}
        expected = earlier(*args)[0]
        for t in (24448, 24576, 27648):
            row = observe(*args, t)[0]
            assisted = row.pop("assisted")
            self.assertEqual(expected, row)
            self.assertEqual(set(assisted), set(SPLITS) if t >= 24576 else set())
            for p, result in assisted.items():
                for m in ("strict", "exact"):
                    pair = result["to_ab"]["paired"][m]
                    self.assertEqual(pair["kept"]+pair["lost"], expected["native"][p]["BA"][m])
                    self.assertEqual(pair["kept"]+pair["gained"], result["to_ab"][m])
