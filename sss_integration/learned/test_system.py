"""CPU plumbing and failure tests. No historical parent or benchmark answers needed."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import torch
from torch import nn
from torch.nn.functional import one_hot

from sss.records import digest
from sss.suites.ascii_school.learned.comparisons import (ScoreRow, compare, four_arms,
                                                          depth_contrast, bridge_contrast)
from tools.residual.learned.policies import coverage, render
from tools.residual.learned.online import verify_scores, consolidate, render as online_render
from sss.suites.ascii_school.learned.curriculum import bank
from sss.suites.ascii_school.learned.diagnose import probes, truth, edit_scores, PAYLOAD, STOP
from tools.residual.learned.alternatives import intervention_intervals
from ..dnpa_probe import identity
from ..reader_substeps import initialized
from .bridge import exercise
from .controller import Census, execute, fresh_policy, lesson, requests
from .evaluate import evaluate, require_equal
from .online import Live, census
from .screen import subpanel, validate
from .train import identify, reading, run_one, SPLITS


class MockCall(nn.Module):
    """A test double exercising the embedding boundary with known valid free calls."""

    def __init__(self):
        super().__init__()
        self.token = nn.Embedding.from_pretrained(torch.eye(32), freeze=True)
        self.eval()

    def forward(self, tokens, second=None, previous=None):
        if previous is not None:
            tokens = torch.cat((tokens, previous[:, None]), 1)
        start = self.token(tokens)[:, 0].argmax(-1)
        table = tokens[:, 2:98].reshape(len(tokens), 24, 4)
        ix = ((table[:, :, 0] == start[:, None]) & (table[:, :, 1] == tokens[:, 1:2])).int().argmax(-1)
        result = table[torch.arange(len(tokens)), ix, 3]
        symbol = result-(tokens[:, 98] == 30).long()*PAYLOAD
        both = torch.stack((symbol, torch.full_like(symbol, STOP)), 1)
        return [(one_hot(both, 32).float()*25,)]


class System(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        torch.use_deterministic_algorithms(True)
        cls.episodes = bank("validation")[:1]
        cls.net = MockCall()
        cls.tape, _ = census(cls.net, cls.episodes)

    def test_controls(self):
        proof = exercise(self.net, self.episodes, self.tape, lambda: None)
        self.assertEqual(proof["scores"]["all"]["strict"], 192)
        plain = evaluate(None, self.tape, self.episodes, "balanced")
        known = four_arms((plain, plain), (plain, plain))
        self.assertEqual(known['macro'], 0.)
        self.assertEqual(known["matched"]["BA"]["retained"], 12)
        channels = []
        for mode in ("token", "onehot", "latent"):
            ref = evaluate(None, Live(self.net, self.episodes, mode), self.episodes, "balanced")
            require_equal(plain, ref)
            channels.append(ref)
            for edit in ("shift", "donor"):
                out = evaluate(None, Live(self.net, self.episodes, mode, edit), self.episodes, "balanced")
                self.assertEqual(out["scores"]["all"]["endpoint"], 0)
                counts = out["counterfactual"]
                self.assertEqual(counts["eligible"], 192*6)
                self.assertEqual(counts["responded"], 192*6)
                with self.assertRaises(ValueError):
                    require_equal(ref, out)
        contrast = bridge_contrast([channels[0]]*2, [channels[2]]*2)
        self.assertEqual(contrast["contrasts"]["BA"]["retained"], 12)
        self.assertTrue(compare(plain, plain, ["common"])["common"]["gate"])
        validate("depth", "balanced", 8, 9216)
        for cfg in (("depth", "binary", 2, 9216), ("supplied", "balanced", 4, 12288),
                    ("zero", "concentrated", 2, 12288), ("shift", "balanced", 2, 0)):
            with self.assertRaises(ValueError):
                validate(*cfg)

    def test_depth(self):
        for length in (2, 3, 4, 8):
            rows = subpanel(self.net, None, self.episodes, "balanced", "depth-reference", length, lambda: None)
            self.assertEqual(rows["plain"]["scores"]["all"]["strict"], {2: 24, 3: 48, 4: 60, 8: 60}[length])
            require_equal(rows["plain"], rows["oracle"])
            result = depth_contrast(rows["plain"], rows["oracle"], rows["plain"], length)
            self.assertTrue(all(r["gap"]["lost"] == 0 for r in result.values()))
        policy, _ = fresh_policy(7613)
        q = requests([(0, 0, (1, 0), 0)])
        with self.assertRaises(ValueError):
            execute(policy, q, self.tape, oracle=torch.zeros(1, 1), trace=True)
        model, _ = initialized(7613, True, "cpu", True)
        model.eval().requires_grad_(False)
        fixed = identity(model)
        result = subpanel(model, policy, self.episodes, "balanced", "ordinary", 2, lambda: None)
        require_equal(result["token"], result["onehot"])
        self.assertEqual(identity(model), fixed)

    def test_checkpoint_interval(self):
        source = self.tape.tokens.repeat(64, 1, 1, 1, 1, 1, 1)
        tape = {k: (self.episodes, Census(source)) for k in SPLITS}
        policy, opt = fresh_policy(7612)
        data, order = lesson(7612, "balanced", 6)
        record = identify(7612, "balanced", "a"*64, order, tape, identity(policy))
        grant = dict(owner="unit", code="d"*64, allocation="test")
        with TemporaryDirectory() as d, patch("sss_integration.learned.train.check_grant"):
            home = Path(d)
            r1 = run_one(policy, opt, home, record, data, tape, grant, grant["code"], 0)
            with self.assertRaises(ValueError):
                run_one(policy, opt, home, record, data, tape, grant, "0"*64, 0)
            r2 = run_one(policy, opt, home, record, data, tape, grant, grant["code"], 0)
            self.assertEqual(r1, r2)
            check, _, evidence, _ = reading(home, record, 0)
            self.assertEqual(identity(check), identity(policy))
            self.assertEqual(evidence["step"], 0)
            folder = home/digest(record)
            (folder/r1["folder"]/"observations.json").write_text("{}")
            with self.assertRaises(ValueError):
                reading(home, record, 0)

    def test_contrasts(self):
        cases, _ = probes(6)
        responses = [[[truth(r, k)[op], STOP] for r in (a, b)] for _, k, op, _, a, b in cases]
        summary = edit_scores(cases, responses)
        self.assertEqual(sum(x["n"] for x in summary.values()), len(cases))
        stats = intervention_intervals(cases, responses)
        self.assertTrue(all(s["mean"] == 1. for s in stats.values()))

    def test_report(self):
        boot = ("practice", "validation", "fresh")
        for arm in ("binary", "concentrated", "balanced"):
            if arm == "binary":
                tape = Census(self.tape.tokens[:, :1])
                tables = tuple((p[0],) for p in self.episodes)
            else:
                tape = self.tape
                tables = self.episodes
            raw = evaluate(None, tape, tables, arm)
            compact = ScoreRow(raw)
            self.assertNotIn("events", compact)
            with self.assertRaises(ValueError):
                ScoreRow({**raw, "events": raw["events"][:-1]})
            record = dict(arm=arm, seed=7612, size=30451712, parent="a"*64, order="b"*64, bank="c"*64)
            fixture = dict(panels=dict.fromkeys(boot, compact), intervals=[])
            report = coverage(record, dict.fromkeys((0, 3072, 6144, 9216, 12288), fixture), {})
            totals = report["panels"]["fresh"]["retention"]
            for family in ("familiar", "held"):
                for suffix in ("_only", "_crossing"):
                    label = family+suffix
                    self.assertEqual(totals[label]["n"], raw["scores"].get(label, {}).get("groups", 0))
            self.assertEqual(totals["BA"]["strict"]["retained"], 12)
            self.assertIn("| 12/12 |", render({f"7612-{arm}": report}))

    def test_online_summary(self):
        empty = consolidate({})
        self.assertIn("Pending".lower(), online_render({"7612/fresh": empty}))
        targets = self.episodes
        chan = lambda mode, change="unchanged": evaluate(None, Live(self.net, targets, mode, change),
                                                         targets, "balanced")
        simple = chan("plain")
        perfect = dict(token=chan("token"), onehot=chan("onehot"), latent=chan("latent"))
        ref = verify_scores(dict(plain=simple, token=chan("token", "shift")), dict(
            bundle="supplied", arm="balanced", length=2))
        frozen = verify_scores(perfect, dict(bundle="ordinary", arm="balanced", length=2), simple)
        policies = {("balanced", 12288, "supplied", 2): ref}
        for step in (9216, 12288):
            policies["balanced", step, "ordinary", 2] = frozen
            for name in ("balanced", "concentrated"):
                policies[name, step, "learned", 2] = verify_scores(dict(
                    plain=simple, token=perfect["token"]), dict(bundle="learned", arm=name, length=2), simple)
        panel = consolidate(policies)
        self.assertEqual(panel["transfers"]["comparison"]["contrasts"]["BA"]["retained"], 12)
        self.assertIn("12/12", online_render({"7612/fresh": panel}))
        invalid = dict(perfect, onehot=chan("onehot", "shift"))
        with self.assertRaisesRegex(ValueError, "Channel"):
            verify_scores(invalid, dict(bundle="ordinary", arm="balanced", length=2))
