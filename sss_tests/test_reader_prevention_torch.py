"""Practice-only checks of gradient timing, sham replay and matched counts."""

from copy import deepcopy
from importlib.util import find_spec
import unittest

from sss.records import digest
from sss.suites.ascii_school.reader_compose import training
from sss.suites.ascii_school.reader_prevention import (
    ARMS, METRICS, OFFSETS, SPLITS, contrasts, rehearsal,
)
from sss.suites.ascii_school.reader_substeps import panels


@unittest.skipUnless(find_spec("torch"), "optional torch adapter")
class Gradients(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import torch
        from sss_integration.reader_prevention import encode, inputs
        cls.addClassCleanup(torch.set_num_threads, torch.get_num_threads())
        cls.addClassCleanup(torch.set_rng_state, torch.get_rng_state())
        torch.set_num_threads(1)
        data = panels()
        banks = rehearsal(7612, data["practice"])
        pins = dict(fields={m: digest(v) for m, v in banks.items()})
        cls.fields = inputs(banks, pins, "cpu")
        cls.bank = encode(training({"practice": data["practice"][:4]}), "cpu")
        # Exercise both named panel slots using only synthetic practice tables.
        cls.probes = {p: data["practice"][4+4*i:8+4*i] for i, p in enumerate(SPLITS)}

    def setUp(self):
        import torch
        from sss_integration.reader_prevention import initialized, take, update
        from sss_integration.structured_horizon import snapshot
        self.net, self.opt = initialized(7612, True, "cpu", True)
        update(self.net, self.opt, take(self.bank, torch.arange(8)), "both")
        self.parent = deepcopy(snapshot(self.net, self.opt, {}, {"rows": [{"step": 1}]}, "cpu"))
        self.batch = take(self.bank, torch.arange(8, 16))

    def test_same_adamw_step_as_two_backwards_before_clip(self):
        import torch
        from torch.nn import functional as F
        from sss_integration.reader_compose import loss
        from sss_integration.reader_ordered import costs
        from sss_integration.reader_prevention import practice, restore
        from sss_integration.dnpa_regularization import full_match
        net, opt = self.net, self.opt
        x, op, y, loc, match = self.batch
        for name, step in (("early", 1), ("early", 16), ("swap_early", 17),
                           ("late", 16), ("swap_late", 17), ("late", 32), ("late", 33)):
            bank = self.fields["swap" if name.startswith("swap") else "target"]
            restore(net, opt, self.parent, "cpu")
            event, value, active = practice(net, opt, self.batch, bank, name, step)
            measured = deepcopy((net.state_dict(), opt.state_dict()))
            restore(net, opt, self.parent, "cpu")
            stages = net(x, op, y[:, 0])
            main = loss(stages, y, loc, match, "off")[0]
            (main+sum(0.*cost for cost in costs(stages, loc))).backward()
            live = (step <= 16 if name.endswith("early") else 16 < step <= 32)
            self.assertIs(active, live)
            if step <= 32:
                fx, fy = bank[(step-1) % 16]
                pred = net(fx, previous=fy[:, 0])[-1][0]
                extra = F.cross_entropy(pred.flatten(0, 1), fy.flatten())
                self.assertEqual(float(extra.detach()), float(value))
                if live:
                    extra.backward()
            else:
                self.assertIsNone(value)
            norm = torch.nn.utils.clip_grad_norm_(net.parameters(), 1., error_if_nonfinite=True)
            self.assertEqual(float(event[2]), float(norm))
            opt.step()
            opt.zero_grad(set_to_none=True)
            self.assertTrue(full_match(measured, (net.state_dict(), opt.state_dict())))

    def test_full_prefix_then_delayed_onset(self):
        from sss_integration.reader_prevention import identity, practice, restore, verify_step
        net, opt = self.net, self.opt
        models = {}
        for name in ("sham", "late", "swap_late"):
            restore(net, opt, self.parent, "cpu")
            models[name] = []
            for t in range(1, 18):
                side = self.fields["swap" if name == "swap_late" else "target"]
                practice(net, opt, self.batch, side, name, t)
                verify_step(net, opt, t+1)
                models[name].append(identity(net))
            self.assertEqual(models[name][:16], models["sham"][:16])
        self.assertEqual(len({v[-1] for v in models.values()}), 3)

    def test_regenerate_long_intervals_from_short_probes(self):
        import torch
        from sss_integration.reader_prevention import (
            answer_split, changes, event_records, familiar, fork, observe, prepare_sample, take, update,
        )
        net, opt = self.net, self.opt
        ids = torch.arange(8, 32).view(3, 8)
        batches = [take(self.bank, b) for b in ids]
        proof = answer_split(net, opt, batches[:2], "cpu", self.parent)
        sample = {p: (q, familiar(q[-1])) for p, q in prepare_sample(self.probes).items()}
        first, prev, _ = observe(net, opt, sample, "cpu", {})
        events = event_records([update(net, opt, batch, "answer") for batch in batches])
        end, _, _ = observe(net, opt, sample, "cpu", prev)
        anchor = dict(rows=[dict(first, offset=0, step=1), dict(end, offset=3, step=4)], updates=events)
        sham = None
        for name in ("sham", "late"):
            arm, _, spans = fork(net, opt, self.parent, self.bank, ids, self.fields, sample, "cpu",
                                 name, proof, anchor, offsets=(0, 1, 3), sham=sham)
            if sham is None:
                self.assertEqual(spans, [changes(end["scores"])])
                sham = arm
            else:
                self.assertEqual(arm["prefix_models"], sham["prefix_models"])
                self.assertEqual(arm["updates"], sham["updates"])


@unittest.skipUnless(find_spec("torch"), "optional torch adapter")
class Histories(unittest.TestCase):
    def test_bits_pair_directions_and_equal_lag(self):
        import torch
        from sss_integration.reader_prevention import histories, lag_pairs, transitions
        flags, hits = {}, {}
        for i, name in enumerate(ARMS):
            flags[name] = {}
            for j, k in enumerate(OFFSETS):
                flags[name][k] = {}
                for p in SPLITS:
                    items = {q for q in range(96) if (q+i+j) % 12 < j+1}
                    hits[name, k, p] = items
                    flags[name][k][p] = dict.fromkeys(METRICS, torch.tensor([q in items for q in range(96)]))
        for row in histories(flags):
            counts = [0]*256
            for q in range(96):
                code = sum(2**i for i, k in enumerate(OFFSETS) if q in hits[row["arm"], k, row["panel"]])
                counts[code] += 1
            self.assertEqual(row["counts"], counts)
        same, lag = transitions(flags, schedule=contrasts), lag_pairs(flags)
        self.assertEqual((len(same), len(lag)), (1120, 84))
        for r in same+lag:
            def group(side):
                return hits[r[side], r.get("offset", r.get(side+"_offset")), r["panel"]]
            a, b = group("before"), group("after")
            self.assertEqual((r["kept"], r["gained"], r["lost"]), (len(a & b), len(b-a), len(a-b)))
