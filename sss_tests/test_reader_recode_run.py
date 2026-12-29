"""Bind both snapshots and reproduce complete paths with real input packing."""

from copy import deepcopy
from importlib.util import find_spec
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from sss.suites.ascii_school.reader_rehearse import ARMS, ASSISTED, SEEDS, SPLITS, START, assigned
from sss.suites.ascii_school.reader_substeps import panels
from sss.suites.ascii_school.structured_teaching import PAYLOAD, STOP
from tools.residual import reader_recode_verify as v
from tools.residual.reader_recode import N, RULES, measure
from sss_tests.test_reader_recode import artificial, perfect


def fixture(seed=SEEDS[0]):
    # These short reports exercise the join after upstream verification.
    pairs = panels()["practice"][:8]
    result, _ = measure(pairs, *artificial(pairs, lambda a, f, gold, q: gold))
    ref = dict(seed=seed, arms={})
    for wave in range(3):
        name = assigned(seed, wave)
        rows, saved = [], []
        for t in ASSISTED:
            pin = seed*1000000+wave*100000+t
            model = f"{pin:064x}"
            saved.append(dict(offset=t, model=model, sha256=f"{pin+1:064x}", size=365492435))
            rows.append(dict(offset=t, model=model, step=START+t,
                             scores={p: perfect() for p in SPLITS}))
        ref["arms"][name] = dict(wave=wave, rows=rows, snapshots=saved)
    parts = []
    for name in ARMS:
        for t in ASSISTED:
            attrs, _ = v.source(ref, name, t)
            row = dict(**attrs, timing=dict.fromkeys(v.CLOCKS, 1.), elapsed=12., peak=100,
                       scores={p: deepcopy(result) for p in SPLITS})
            parts.append(dict(**v.pins(ref), record=row))
    return ref, parts


class Binding(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ref, cls.parts = fixture()

    def test_unordered_input_and_ordered_output(self):
        report = v.join(reversed(self.parts), self.ref)
        self.assertEqual(v.verify(json.loads(json.dumps(report)), self.ref), report)
        self.assertEqual(set(report["arms"]), set(ARMS))
        for name, pair in report["arms"].items():
            self.assertEqual([r["arm"] for r in pair], [name]*2)
            self.assertEqual(tuple(r["offset"] for r in pair), ASSISTED)
        pair.reverse()
        with self.assertRaises(ValueError):
            v.verify(report, self.ref)

    def test_missing_or_repeated(self):
        for sequence in ([], self.parts[1:], self.parts+self.parts[:1], self.parts[1:]+self.parts[1:2]):
            with self.assertRaises(ValueError):
                v.join(sequence, self.ref)

    def test_wrong_state_or_timing(self):
        for key, value in (("wave", 8), ("step", 1), ("peak", False), ("elapsed", 8.),
                           ("sha256", "0"*64), ("model", "3"*64), ("requests", [])):
            wrong = deepcopy(self.parts)
            wrong[0]["record"][key] = value
            with self.assertRaises(ValueError, msg=key):
                v.join(wrong, self.ref)
        for change in (dict(restore=-1), dict(restore=float("inf")), dict(extra=0.)):
            wrong = deepcopy(self.parts)
            wrong[0]["record"]["timing"].update(change)
            with self.assertRaises(ValueError):
                v.join(wrong, self.ref)

    def test_wrong_plan_source_or_stack(self):
        for key, value in (("reference", "f"*64), ("seed", SEEDS[1]), ("plan", "0"*64)):
            wrong = deepcopy(self.parts)
            wrong[1][key] = value
            with self.assertRaises(ValueError):
                v.join(wrong, self.ref)
        for change in (dict(deterministic=1), dict(batch=16), dict(forward_batches=96)):
            wrong = deepcopy(self.parts)
            wrong[-1]["stack"].update(change)
            with self.assertRaises(ValueError):
                v.join(wrong, self.ref)

    def test_other_program_or_panel_mismatch(self):
        wrong = deepcopy(self.parts)
        wrong[-1]["record"]["scores"]["fresh"]["AB"]["scores"]["KK"]["both"] = 0
        with self.assertRaises(ValueError):
            v.join(wrong, self.ref)
        # The joined records share their panel data with the class fixture.
        valid = v.join(self.parts, self.ref)
        report = deepcopy(valid)
        del report["arms"][ARMS[0]][0]["scores"][SPLITS[0]]
        with self.assertRaisesRegex(ValueError, "Unexpected fields"):
            v.verify(report, self.ref)
        self.assertIn(SPLITS[0], valid["arms"][ARMS[0]][0]["scores"])
        self.assertEqual(v.join(self.parts, self.ref), valid)


@unittest.skipUnless(find_spec("torch"), "optional torch adapter")
class Capture(unittest.TestCase):
    def setUp(self):
        import torch
        self.addCleanup(torch.set_num_threads, torch.get_num_threads())
        self.addCleanup(torch.set_rng_state, torch.get_rng_state())
        torch.set_num_threads(1)
        self.pairs = panels()["practice"][:8]

    def test_one_or_two_trees_preserve_reference_checks(self):
        from sss_integration import reader_recode as p

        current, old = Path("current"), Path("previous")
        for arg, expected in ((None, current), (old, old)):
            with (patch.object(p, "source", return_value=("design", "parent", "child")) as source,
                  patch.object(p, "anchor", return_value="prior") as anchor,
                  patch.object(p, "controls", return_value="checks") as controls,
                  patch.object(p, "read", return_value="report") as read,
                  patch.object(p, "check", return_value="verified") as check):
                got = p.load_history(current, 7612, "panels", prior_root=arg)
                self.assertEqual(got, ("design", "child", "prior", "verified"))
                source.assert_called_once_with(expected, 7612, "panels")
                anchor.assert_called_once_with(expected, "design")
                controls.assert_called_once_with("panels")
                read.assert_called_once_with(current/"rehearse-7612.json")
                check.assert_called_once_with("report", "design", "prior", "checks")

    def test_changed_history_does_not_fall_back(self):
        from sss_integration import reader_recode as p

        with (patch.object(p, "source", side_effect=ValueError("broken prior")) as source,
              patch.object(p, "read") as read):
            with self.assertRaisesRegex(ValueError, "broken prior"):
                p.load_history(Path("new"), 7613, "panels", prior_root=Path("old"))
            source.assert_called_once_with(Path("old"), 7613, "panels")
            read.assert_not_called()

    def test_exact_solver_and_membership(self):
        import torch
        from sss_integration import reader_recode as p

        class Solver:
            training = False
            calls = 0

            def __call__(self, x, previous=None):
                self.calls += 1
                rows = x[:, 2:98].reshape(-1, 24, 4)
                route = (rows[:, :, :2] == x[:, None, :2]).all(-1).float()
                i = torch.arange(len(x))
                value = rows[i, route.argmax(-1), 3].long()
                symbol = value-PAYLOAD*(x[:, -1] == 30).long()
                logits = torch.zeros(len(x), 2, 32)
                logits[i, 0, symbol] = 1.
                logits[:, 1, STOP] = 1.
                return [(logits, None, route)]*2

        net, timing = Solver(), {}
        split, t = "fresh", ASSISTED[0]
        row = dict(offset=t, scores={split: perfect()})
        flags = {(t, split, k): bytes([1])*N for k in ("b_returned", "path", "strict")}
        result = p.observe(net, self.pairs, "cpu", row, split, flags, timing)
        self.assertEqual(net.calls, 60)
        self.assertEqual(set(timing), {"fresh_setup", "fresh_decode", "fresh_score"})
        for group in result.values():
            for rule in RULES:
                self.assertEqual(group["scores"][rule]["path_strict"], N)
        for key in flags:
            with self.assertRaisesRegex(ValueError, "membership"):
                p.observe(net, self.pairs, "cpu", row, split, {**flags, key: bytes(N)}, {})

    def test_against_original_probe_on_mini_reader(self):
        import torch
        from sss_integration import reader_recode as p
        from sss_integration.reader_switch_probe import panel

        net, _ = p.initialized(7612, True, "cpu", True)
        net.eval()
        split, t = "validation", ASSISTED[-1]
        with torch.inference_mode():
            sample = p.prepare_sample({split: self.pairs})[split]
            first = {}
            prior, masks = panel(net, sample, "cpu", None, first_hits=first)
            ba = masks["BA"]["self_full"]
            flags = {(t, split, name): bytes(x.tolist()) for name, x in
                     (("b_returned", first["B"]), ("path", ba["original"]), ("strict", ba["strict"]))}
            row = dict(offset=t, scores={split: prior})
            rng = torch.get_rng_state()
            output = p.observe(net, self.pairs, "cpu", row, split, flags, {})
            self.assertTrue(torch.equal(rng, torch.get_rng_state()))
            self.assertFalse(net.training)
            for name, scores in output.items():
                for rule, mode in (("KV", "self_full"), ("VV", "value")):
                    record = prior["programs"][name]["arms"][mode]
                    for k in ("first", "both", "path_strict", "exact", "final_only", "valid"):
                        self.assertEqual(scores["scores"][rule][k], record[k])
