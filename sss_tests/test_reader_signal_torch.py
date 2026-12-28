"""Small practice-only checks of resets, familiar inference and paired probes."""

from copy import deepcopy
from importlib.util import find_spec
import unittest
from unittest.mock import patch

from sss.suites.ascii_school.reader_compose import training
from sss.suites.ascii_school.reader_signal import EXECUTION, FAMILIAR, OFFSETS, coincidences
from sss.suites.ascii_school.reader_substeps import panels


@unittest.skipUnless(find_spec("torch"), "optional torch adapter")
class Forks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import torch
        from sss_integration.reader_signal_probe import familiar
        from sss_integration.reader_switch_probe import prepare_sample
        cls.addClassCleanup(torch.set_num_threads, torch.get_num_threads())
        cls.addClassCleanup(torch.set_rng_state, torch.get_rng_state())
        torch.set_num_threads(1)
        cls.data = {"practice": panels()["practice"][:4]}
        cls.prepared = prepare_sample(cls.data)
        cls.sample = {s: (q, familiar(q[-1])) for s, q in cls.prepared.items()}

    def setUp(self):
        import torch
        from sss_integration.reader_compose import encode, take
        from sss_integration.reader_ordered import update
        from sss_integration.reader_substeps import initialized
        from sss_integration.structured_horizon import snapshot
        self.cases = training(self.data)
        self.bank = encode(self.cases, "cpu")
        self.ids = torch.arange(8, 32).view(3, 8)
        self.net, self.opt = initialized(7612, True, "cpu", True)
        update(self.net, self.opt, take(self.bank, torch.arange(8)), "both")
        self.parent = deepcopy(snapshot(self.net, self.opt, {}, {"rows": [{"step": 1}]}, "cpu"))

    def test_all_forks_match_uninterrupted(self):
        from sss_integration.reader_ba_long import restore
        from sss_integration.reader_compose import take
        from sss_integration.reader_ordered import update
        from sss_integration.reader_signal import event_records, fork
        from sss_integration.reader_switch_early import check_state, repeat, restart_from_parent
        from sss_integration.structured_horizon import snapshot
        net, opt = self.net, self.opt
        offsets = (0, 1, 3)
        batches = [take(self.bank, i) for i in self.ids]
        proof = restart_from_parent(net, opt, batches[:2], "cpu", self.parent)
        baseline, _ = repeat(net, opt, self.bank, self.ids, self.prepared, "cpu", 1, offsets, proof)
        control, models = None, set()
        for signal in EXECUTION:
            restore(net, opt, self.parent, "cpu")
            expected = event_records([update(net, opt, b, signal) for b in batches])
            end = deepcopy(snapshot(net, opt, {}, {"rows": [{"step": 4}]}, "cpu"))
            arm, flags = fork(net, opt, self.parent, self.bank, self.ids, self.sample,
                              "cpu", signal, proof, baseline, offsets=offsets, control=control)
            check_state(net, opt, "cpu", end)
            self.assertEqual(arm["updates"], expected)
            self.assertEqual(tuple(flags), offsets)
            for batch, event in zip(self.ids, expected, strict=True):
                matches = coincidences([self.cases[j] for j in batch])
                self.assertEqual(matches, {k: event[k] for k in matches})
            if signal == "both":
                control = arm
            models.add(arm["rows"][-1]["model"])
        self.assertEqual(len(models), 5)
        # A reversed practice order must fail against the existing prefix.
        with self.assertRaisesRegex(ValueError, "Reference reading"):
            fork(net, opt, self.parent, self.bank, self.ids.flip(0), self.sample, "cpu",
                 "both", proof, baseline, offsets=offsets)

    def test_only_familiar_and_stop_from_generated_symbol(self):
        import torch
        from sss_integration.reader_signal_probe import observe
        native, last = [], []
        real = self.net.forward

        def watched(tokens, second=None, previous=None):
            if second is not None:
                self.assertFalse(((tokens[:, 1] == 13) & (second == 12)).any())
                native.append(len(tokens))
                if previous is not None:
                    self.assertTrue(torch.equal(previous, last.pop()))
            result = real(tokens, second, previous)
            if second is not None and previous is None:
                last.append(result[-1][0][:, 0].argmax(-1))
            return result

        with patch.object(self.net, "forward", side_effect=watched) as calls:
            row, _, flags = observe(self.net, self.opt, self.sample, "cpu", {})
        self.assertEqual(calls.call_count, 48)
        self.assertEqual(native, [32]*18)
        self.assertFalse(last)
        self.assertEqual(tuple(row["native"]["practice"]), FAMILIAR)
        for p in FAMILIAR:
            self.assertEqual(row["native"]["practice"][p]["exact"], int(flags["practice"][p].sum()))

    def test_native_oracle_and_wrong_stop(self):
        from sss_integration.reader_signal_probe import native_counts
        _, _, y, loc, groups = self.sample["practice"][1]
        scores, _ = native_counts((y, loc, loc), y, loc, groups)
        for row in scores.values():
            self.assertTrue(all(v == (0 if k == "order_flips" else 48) for k, v in row.items()))
        bad = y.clone()
        bad[groups["AB"][0, 0], 1] = 0
        row = native_counts((bad, loc, loc), y, loc, groups)[0]["AB"]
        self.assertEqual([row[k] for k in ("symbol", "stop", "exact", "key_both", "order_both",
                                          "three", "order_flips")], [48, 47, 47, 46, 47, 46, 1])

    def test_probe_drift_fails(self):
        import torch
        from sss_integration.reader_signal_probe import native_decode, observe

        def perturb(*args):
            torch.rand(1)
            return native_decode(*args)

        with patch("sss_integration.reader_signal_probe.native_decode", perturb):
            with self.assertRaisesRegex(ValueError, "Signal probe changed"):
                observe(self.net, self.opt, self.sample, "cpu", {})

    def test_paired_counts_use_membership(self):
        import torch
        from sss.suites.ascii_school.reader_signal import METRICS, SPLITS
        from sss_integration.reader_signal_probe import transitions
        a = torch.arange(96) < 60
        flags = {arm: {k: {s: dict.fromkeys(METRICS, a.roll(i) if k else a)
                           for s in SPLITS} for k in OFFSETS} for i, arm in enumerate(EXECUTION)}
        rows = transitions(flags)
        self.assertEqual(len(rows), 700)
        for row in rows:
            diff = abs(EXECUTION.index(row["after"])-EXECUTION.index(row["before"])) if row["offset"] else 0
            self.assertEqual((row["kept"], row["lost"], row["gained"]), (60-diff, diff, diff))
