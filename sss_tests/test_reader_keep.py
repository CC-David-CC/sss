"""Same-start intervention checks and an exact replay on practice examples only."""

from copy import deepcopy
from importlib.util import find_spec
from itertools import product
from pathlib import Path
import unittest
from unittest.mock import patch

from tools.residual import reader_keep as k
from sss.suites.ascii_school.reader_signal import UPDATE


def grid():
    return {s: {(t, p, m): bytes(k.N) for t, p, m in product(k.TIMES, k.SPLITS, k.METRICS)}
            for s in k.SIDES}


class Histories(unittest.TestCase):
    def test_boundaries(self):
        self.assertEqual(tuple(t-k.WITHDRAW for t in k.TIMES), (0, 1, 8, 16, 32, 128, 512, 1536, 3072))
        for name in k.ARMS:
            self.assertEqual(k.application(name, "off"), "sham")
            self.assertEqual(k.application(name, "on"), name)
        for bad in (("random", "on"), ("target", "kept")):
            with self.assertRaises(ValueError):
                k.application(*bad)

    def test_order_of_starts_and_joint_changes(self):
        g = grid()
        p = k.SPLITS[0]
        hit = bytes([1])+bytes(95)
        for side in k.SIDES:
            for t in (k.TIMES[0], k.TIMES[-1]):
                for m in k.METRICS:
                    g[side][t, p, m] = hit
        for m in k.METRICS:
            g["on"][k.TIMES[-1], p, m] = bytes(95)+bytes([1])
        result = k.histories("target", g)
        prior = [[0, 94], [1, 1], [257 << k.CUT, 1]]
        h = {0: 94, 257+(1 << 9): 1, 1 << 17: 1}
        for table in result.values():
            for r in table:
                if r["panel"] == p:
                    self.assertEqual(k.paired(r["counts"], prior, False), h)
                    with self.assertRaises(ValueError):
                        k.paired(r["counts"], prior, True)
        with self.assertRaises(ValueError):
            k.histories("sham", g)

    def test_different_initial_ids_or_impossible_membership(self):
        for m in ("BA_strict", "path", "strict"):
            g = grid()
            g["on"][k.TIMES[-1], "fresh", m] = bytes([1])*k.N
            with self.assertRaises(ValueError):
                k.histories("target", g)
        g = grid()
        for side, first in zip(k.SIDES, (0, 1)):
            g[side][k.TIMES[0], "fresh", "BA"] = bytes(int(i == first) for i in range(k.N))
        with self.assertRaises(ValueError):
            k.histories("target", g)

    def test_reject_bad_counts_and_clock(self):
        for counts in ([[1, 96]], [[1 << 18, 96]], [[0, 95]], [[2, 96]], [[0, 48], [0, 48]]):
            with self.assertRaises(ValueError):
                k.paired(counts, [[0, 96]], False)
        self.assertEqual(k.paired([[0, 96]], [[1, 12], [5, 84]], True), {0: 96})

    def test_ignore_only_predecessor_at_boundary(self):
        arm = dict(exact=3, change={"kept": 2})
        scores = {"fresh": dict(programs={"BA": dict(arms={"true": arm})})}
        ref = dict(scores=scores, train_s=10., probe_s=2., fit=dict(AA=66))
        row = deepcopy(ref)
        del row["scores"]["fresh"]["programs"]["BA"]["arms"]["true"]["change"]
        self.assertEqual(k.observation(row), k.observation(ref, boundary=True))
        self.assertNotEqual(k.observation(row), k.observation(ref))
        row["fit"]["AA"] -= 1
        self.assertNotEqual(k.observation(row), k.observation(ref, boundary=True))

    def test_withdrawal_checks_each_update(self):
        event = dict(dict.fromkeys(UPDATE, .5), field=None, applied=False, scale=1.)
        original = [dict(event, answer=v) for v in (.25, .75)]
        saved = k.interval(original, k.WITHDRAW, k.WITHDRAW+2, "swap")
        events = [dict(e, field=2.) for e in original]
        k.replay(events, k.WITHDRAW, k.WITHDRAW+2, saved)
        for bad in (events[::-1], [events[0], dict(events[1], applied=True)], original):
            with self.assertRaises(ValueError):
                k.replay(bad, k.WITHDRAW, k.WITHDRAW+2, saved)

    def test_no_incomplete_reports(self):
        with self.assertRaises(ValueError):
            k.join([], {"seed": 7612})


@unittest.skipUnless(find_spec("torch"), "optional torch adapter")
class Replay(unittest.TestCase):
    def test_only_source_and_anchor_can_use_prior_root(self):
        from sss_integration import reader_keep as r
        current, prior = Path("new"), Path("old")
        for option in (None, prior):
            with patch.multiple(r, source=unittest.mock.DEFAULT, anchor=unittest.mock.DEFAULT,
                                read=unittest.mock.DEFAULT, check=unittest.mock.DEFAULT,
                                controls=unittest.mock.DEFAULT) as mocked:
                lesson = mocked["source"].return_value = ("pins",)
                mocked["read"].return_value = "current"
                got, anchor, checked = r.inputs_and_reference(current, 7612, "data", option)
                self.assertEqual(got, lesson)
                mocked["source"].assert_called_once_with(option or current, 7612, "data")
                mocked["anchor"].assert_called_once_with(option or current, "pins")
                mocked["read"].assert_called_once_with(current/"rehearse-7612.json")
                mocked["check"].assert_called_once_with("current", "pins", anchor,
                                                       mocked["controls"].return_value)
                self.assertEqual(checked, mocked["check"].return_value)

    def test_off_matches_direct_then_on_uses_identical_field_bank(self):
        import torch
        from sss_integration import reader_keep as r
        from sss_integration.reader_ordered import update
        from sss_integration.structured_horizon import snapshot
        from sss.suites.ascii_school.reader_compose import training
        from sss.suites.ascii_school.reader_prevention import rehearsal

        self.addCleanup(torch.set_num_threads, torch.get_num_threads())
        self.addCleanup(torch.set_rng_state, torch.get_rng_state())
        torch.set_num_threads(1)
        device, seed = "cpu", 7612
        net, opt = r.initialized(seed, True, device, True)
        data = r.panels()
        cases = training(data)
        bank, fit = r.encode(cases, device), r.encode(cases[:288], device)
        # Only practice data. The two labels are for the probe interface.
        pairs = {s: data["practice"][8+8*i:16+8*i] for i, s in enumerate(r.SPLITS)}
        sample = {s: (m, r.aligned(m[-1])) for s, m in r.prepare_sample(pairs).items()}
        extra = rehearsal(seed, data["practice"])["swap"]
        fields = tuple(torch.tensor([[pair[i] for pair in b] for b in extra[:16]]) for i in (0, 1))
        ids = torch.arange(128).view(-1, 8)
        overlaps = [r.coincidences([cases[i] for i in batch]) for batch in ids]
        update(net, opt, r.take(bank, ids[-1]), "both")
        parent = deepcopy(snapshot(net, opt, {}, {"rows": [{"step": 1}]}, device))
        prev = r.observe(net, opt, sample, fit, device, {}, k.OFFSETS[k.CUT-1])[1]
        old = dict(rows=[None]*k.CUT, intervals=[None]*k.CUT)
        raw = {}
        start = 1-k.WITHDRAW
        done = 0
        for t in k.TIMES[:4]:
            if t > k.WITHDRAW:
                events = [(update(net, opt, r.take(bank, ids[i]), "both"), None, False)
                          for i in range(done, t-k.WITHDRAW)]
                old["intervals"].append(k.interval(r.records(events), done+k.WITHDRAW, t, "swap"))
                done = t-k.WITHDRAW
            stats, prev, flags = r.observe(net, opt, sample, fit, device, prev, t)
            old["rows"].append(dict(stats, offset=t, step=start+t))
            r.collect(flags, t, raw)
        final = deepcopy(snapshot(net, opt, {}, {"rows": [{"step": 17}]}, device))
        with patch.object(r, "START", start):
            for side in k.SIDES:
                action = k.application("swap", side)
                r.restore(net, opt, parent, device)
                proof = r.restart(net, opt, bank, ids, fields, action, device, parent)
                branch, bits = r.cycle(net, opt, bank, ids, fields, action, sample, fit, device,
                                       proof, overlaps, old, raw, schedule=k.TIMES[:4])
                self.assertEqual(len(branch["prefix"]), 16)
                self.assertEqual(sum(r["applied"] for r in branch["intervals"]), 16*(side == "on"))
                if side == "off":
                    self.assertEqual(bits, raw)
                    r.check_state(net, opt, device, final)
                    off = branch
                else:
                    self.assertNotEqual(r.identity(net), final["model"])
                    self.assertEqual(off["prefix"][0]["field"], branch["prefix"][0]["field"])
        r.restore(net, opt, final, device)
        r.check_state(net, opt, device, final)
        final["cpu"][0] ^= 1
        with self.assertRaises(ValueError):
            r.check_state(net, opt, device, final)
