"""Exact census and practice-only readout checks for the late switch."""

from importlib.util import find_spec
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from sss.suites.ascii_school.reader_key_rank import census
from sss.suites.ascii_school.reader_substeps import panels
from sss.suites.ascii_school.reader_switch_early import (
    ARMS, END, OFFSETS, START, endpoints, subset,
)


class EarlySwitch(unittest.TestCase):
    def test_original_streams(self):
        root = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/substeps"
        for seed in (7612, 7613, 7614):
            old, new, order = endpoints(root, seed)
            self.assertEqual(old["sha256"], new["design"]["field_parent"])
            self.assertEqual(len(order), END)
            self.assertEqual(sum(len(v) for _, v in order[START:]), 24576)
        self.assertEqual(OFFSETS, (0, 1, 8, 32, 128, 512, 1536, 3072))

    def test_original_chunks(self):
        data = panels()
        for split, sample in subset(data).items():
            first, wire = census(sample)
            all_rows, all_wires = census(data[split])
            self.assertEqual(first, all_rows[:384])
            self.assertEqual(wire, all_wires[:768])
            self.assertEqual(len(first)*5*len(OFFSETS)*2//32, 960)
        with self.assertRaises(ValueError):
            subset(dict(data, fresh=data["fresh"][::-1]))


@unittest.skipUnless(find_spec("torch"), "optional torch adapter")
class Probe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import torch
        from sss_integration.reader_substeps import initialized
        from sss_integration.reader_switch_probe import prepare_sample
        cls.addClassCleanup(torch.set_num_threads, torch.get_num_threads())
        cls.addClassCleanup(torch.set_rng_state, torch.get_rng_state())
        torch.set_num_threads(1)
        cls.net, cls.opt = initialized(7612, True, "cpu", True)
        cls.data = {"practice": panels()["practice"][:2]}
        cls.sample = prepare_sample(cls.data)

    def test_identical_legal_stop_and_paths(self):
        from sss_integration.reader_key_panel import diagnose
        from sss_integration.reader_substeps_eval import prepare_tests, probe
        from sss_integration.reader_switch_probe import observe

        prepared = prepare_tests(self.data)
        ref = probe(self.net, prepared, "cpu", True)["practice"]
        expected, paths = diagnose(self.net, "cpu", self.data["practice"],
                                   *(x["practice"] for x in prepared), ref)
        self.net.train()
        with patch.object(self.net, "forward", wraps=self.net.forward) as fn:
            model, results, previous = observe(self.net, self.opt, self.sample, "cpu", {})
            self.assertEqual(fn.call_count, 15)
        self.assertTrue(self.net.training)
        self.assertNotIn('"groups":', json.dumps(results, allow_nan=False))
        again, repeat, _ = observe(self.net, self.opt, self.sample, "cpu", previous)
        self.assertEqual(again, model)
        scores = results["practice"]
        for name in ("A", "B"):
            op, old = scores["operations"][name], expected["operations"][name]
            self.assertEqual(op["self"], old["self"])
            for field in old["value"]:
                self.assertEqual(op["value"][field], old["value"][field])
        for name, item in scores["programs"].items():
            self.assertEqual(set(item["arms"]), set(ARMS))
            self.assertEqual(item["joint"], expected["programs"][name]["joint"]["self"])
            for mode, r in item["arms"].items():
                old = expected["programs"][name]["arms"][mode]
                self.assertEqual(r, {k: v for k, v in old.items() if k != "follows_swap"})
                change = repeat["practice"]["programs"][name]["arms"][mode]["change"]
                for event, mask in paths[name][mode].items():
                    self.assertEqual(previous["practice"][name][mode][event].int().tolist(), mask)
                    self.assertEqual(change[event], dict(kept=sum(mask), lost=0, gained=0))

    def test_rng_change_rejected(self):
        import torch
        from sss_integration.reader_switch_probe import observe

        def noisy(*args):
            torch.rand(1)
            return {}, {}

        with patch("sss_integration.reader_switch_probe.panel", noisy):
            with self.assertRaisesRegex(ValueError, "Probe changed"):
                observe(self.net, self.opt, self.sample, "cpu", {})

    def test_split_and_endpoint_with_and_without_probes(self):
        from copy import deepcopy
        import torch
        from sss.suites.ascii_school.reader_compose import OMIT, training
        from sss_integration.reader_ba_long import restore
        from sss_integration.reader_compose import encode, take
        from sss_integration.reader_compose_run import restart
        from sss_integration.reader_ordered import update
        from sss_integration.reader_substeps import initialized
        from sss_integration.reader_switch_early import check_state, repeat, restart_from_parent
        from sss_integration.structured_horizon import snapshot

        net, opt = initialized(7612, True, "cpu", True)
        bank = encode(training(self.data, False, OMIT), "cpu")
        batches = torch.arange(32).view(4, 8)
        update(net, opt, take(bank, batches[0]), "both")
        parent = deepcopy(snapshot(net, opt, {}, {"rows": [{"step": 1}]}, "cpu"))
        events = [update(net, opt, take(bank, i), "both") for i in batches[1:]]
        expected = deepcopy(snapshot(net, opt, {}, {"rows": [{"step": 4}]}, "cpu"))
        restore(net, opt, parent, "cpu")
        proof = restart(net, opt, [take(bank, i) for i in batches[1:3]], "both", "cpu", advance=update)
        check_state(net, opt, "cpu", parent)
        bounded = restart_from_parent(net, opt, [take(bank, i) for i in batches[1:3]], "cpu", parent)
        self.assertEqual(bounded, dict(proof, split=2, step=3))
        check_state(net, opt, "cpu", parent)
        rows, mean = repeat(net, opt, bank, batches[1:], self.sample, "cpu", 1, (0, 1, 3), proof)
        check_state(net, opt, "cpu", expected)
        self.assertEqual([r["step"] for r in rows], [1, 2, 4])
        self.assertEqual(rows[0]["model"], parent["model"])
        self.assertEqual(rows[-1]["model"], expected["model"])
        self.assertEqual(mean, torch.stack(events).mean(0).tolist())
        for key in ("cpu", "opt"):
            bad = deepcopy(expected)
            if key == "cpu":
                bad[key][0] ^= 1
            else:
                bad[key]["state"][0]["exp_avg"].add_(1.)
            with self.assertRaisesRegex(ValueError, "Different model"):
                check_state(net, opt, "cpu", bad)

    def test_restart_rejects_changed_random_state_with_identical_weights(self):
        from copy import deepcopy
        import torch
        from sss.suites.ascii_school.reader_compose import OMIT, training
        from sss_integration.reader_compose import encode, take
        from sss_integration.reader_ordered import update
        from sss_integration.reader_substeps import initialized
        from sss_integration.reader_switch_early import restart_from_parent
        from sss_integration.structured_horizon import snapshot

        net, opt = initialized(7612, True, "cpu", True)
        bank = encode(training(self.data, False, OMIT), "cpu")
        batches = [take(bank, i) for i in torch.arange(24).view(3, 8)]
        update(net, opt, batches[0], "both")
        parent = deepcopy(snapshot(net, opt, {}, {"rows": [{"step": 1}]}, "cpu"))
        calls = []

        def perturb(*args):
            result = update(*args)
            calls.append(args[-1])
            if len(calls) == 3:
                torch.rand(1)
            return result

        with patch("sss_integration.reader_switch_early.update", perturb):
            with self.assertRaisesRegex(ValueError, "Restart mismatch"):
                restart_from_parent(net, opt, batches[1:], "cpu", parent)
        self.assertEqual(calls, ["both"]*3)
