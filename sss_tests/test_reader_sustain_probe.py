"""Only use practice tables to test the larger native census."""

from importlib.util import find_spec
import unittest

from sss.suites.ascii_school.reader_compose import training
from sss.suites.ascii_school.reader_substeps import panels
from sss.suites.ascii_school.reader_sustain import METRICS, SPLITS


@unittest.skipUnless(find_spec("torch"), "optional torch adapter")
class Observe(unittest.TestCase):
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

    def test_perfect_and_stop_failure(self):
        from sss_integration.reader_sustain_probe import combined
        _, (_, _, y, loc, groups) = self.inputs["fresh"]
        pred = y.clone()
        scores, hits = combined((pred, loc, loc), y, loc, groups)
        for score in scores.values():
            self.assertEqual(score["strict"], 96)
            for edit, counts in score["edits"].items():
                self.assertEqual(counts["both"], 96)
                self.assertEqual(counts["flips"], 0 if edit in ("order", "alternative") else 96)
        self.assertTrue(all(bits.all() for bits in hits.values()))
        pred[groups["BA"][0, 0], 1] = 0
        scores, bits = combined((pred, loc, loc), y, loc, groups)
        self.assertEqual(scores["BA"]["symbol"], 96)
        self.assertEqual(scores["BA"]["exact"], 95)
        self.assertEqual(scores["BA"]["strict"], 94)
        self.assertEqual(scores["AA"]["strict"], 94)
        self.assertEqual(scores["BB"]["strict"], 95)
        self.assertTrue(bits["AB_strict"].all())

    def test_same_visible_counts_as_short_study(self):
        import torch
        from sss_integration.reader_signal_probe import familiar, observe as short
        from sss_integration.reader_substeps import initialized
        from sss_integration.reader_sustain_probe import observe
        net, opt = initialized(7612, True, "cpu", True)
        before = {s: (m, familiar(m[-1])) for s, (m, _) in self.inputs.items()}
        old, _, flags = short(net, opt, before, "cpu", {})
        row, masks, histories = observe(net, opt, self.inputs, self.fit, "cpu", {})
        for k in ("model", "rng", "scores"):
            self.assertEqual(row[k], old[k])
        for s in SPLITS:
            for p, item in old["native"][s].items():
                self.assertEqual(item, {k: row["native"][s][p][k] for k in item})
            self.assertEqual(tuple(histories[s]), METRICS)
            for k, bits in flags[s].items():
                self.assertTrue(torch.equal(bits, histories[s][k]))
            self.assertEqual(masks[s]["BA"]["self_full"]["original"].numel(), 96)

    def test_refuse_omitted_fit(self):
        from sss_integration.reader_sustain_probe import practice_fit
        x, op, y = self.fit[:3]
        mixed = op.clone()
        mixed[x[:, 1] == 13] = 12
        with self.assertRaisesRegex(ValueError, "practice"):
            practice_fit(None, (x, mixed, y), "cpu")
