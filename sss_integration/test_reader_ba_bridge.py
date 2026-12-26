"""Software fixture only. No trained checkpoint, optimizer or external data."""

import unittest

import torch

from sss.suites.ascii_school.structured_teaching import MASK
from .dnpa_probe import identity
from .reader_compose import Composer


class KeySlot(unittest.TestCase):
    @torch.inference_mode()
    def test_header_only_and_no_change_to_native(self):
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(7612)
            for packet in (True, False):
                net = Composer(packet, 32, 64, 4, 8).eval()
                before = identity(net)
                k = torch.arange(32) % 12
                x = torch.randint(0, 26, (32, 99))
                x[:, 0] = k
                instruction = 12+k % 2
                dummy = torch.full_like(x, MASK)
                dummy[:, 0] = k
                for previous in (None, torch.randint(14, 26, (32,))):
                    suffix = None if previous is None else torch.full_like(previous, MASK)
                    table = net(dummy, torch.full_like(k, MASK), suffix)[1][3][:12, 0]
                    native = net(x, instruction, previous)
                    original = native[1][3]
                    self.assertTrue(torch.equal(original[:, 0], table[k]))
                    for codes in (k, (k+1) % 12):
                        calls = []

                        def replace_key(module, args):
                            residual, count, mode, patch = args
                            self.assertIsNone(patch)
                            self.assertTrue(torch.equal(residual, original))
                            changed = residual.clone()
                            changed[:, 0] = table[codes]
                            calls.append(changed)
                            return changed, count, mode, patch

                        handle = net.layers[4].register_forward_pre_hook(replace_key)
                        try:
                            result = net(x, instruction, previous)
                        finally:
                            handle.remove()
                        self.assertEqual(len(calls), 1)
                        self.assertTrue(torch.equal(calls[0][:, 1:], original[:, 1:]))
                        self.assertTrue(torch.equal(result[1][3], original))
                        if torch.equal(k, codes):
                            for a, b in zip(result, native, strict=True):
                                self.assertTrue(all(torch.equal(u, v) for u, v in zip(a, b, strict=True)))
                        else:
                            self.assertTrue((calls[0][:, 0] != original[:, 0]).any(1).all())
                        replay = net(x, instruction, previous)
                        self.assertTrue(torch.equal(replay[-1][0], native[-1][0]))
                self.assertEqual(identity(net), before)


class OfflineRead(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from sss.suites.ascii_school.reader_address import tables
        from .reader_compose_eval import prepare

        (cls.x, cls.op, cls.y, cls.loc, _), cls.groups, *_ = prepare(
            {"validation": tables()["validation"][:1]}, False)["validation"]

    def test_codes_and_frequency(self):
        from .reader_ba_bridge import codes
        from sss.suites.ascii_school.structured_teaching import PAYLOAD

        bank = codes(self.x, self.op, self.loc[:, 0])
        self.assertTrue(torch.equal(bank["predicted"], bank["correct"]))
        self.assertTrue(torch.equal(bank["shifted"].reshape(-1, 12), bank["correct"].reshape(-1, 12).roll(1, 1)))
        records = self.x[:, 2:98].reshape(-1, 24, 4)
        for name in ("correct", "wrong"):
            keys = bank[name]
            self.assertTrue(torch.equal(keys.reshape(-1, 12).sort(1).values.flatten(), self.x[:, 0]))
            target = torch.stack((keys, self.op), 1)
            selected = (records[:, :, :2] == target[:, None]).all(-1)
            answer = records[:, :, 3][selected]
            self.assertTrue(((answer == self.y[:, 0]) == (name == "correct")).all())
        changed = self.x.clone()
        changed[:, 5:98:4] = PAYLOAD
        with self.assertRaisesRegex(ValueError, "Unbalanced"):
            codes(changed, self.op, self.loc[:, 0])
        with self.assertRaisesRegex(ValueError, "all keys"):
            codes(self.x.roll(1, 0), self.op, self.loc[:, 0])
        with self.assertRaisesRegex(ValueError, "Invalid trace"):
            codes(self.x, self.op, self.loc[:, 0]-24)

    @torch.inference_mode()
    def test_free_calls_and_safety(self):
        from .reader_ba_bridge import codes, compare_native, header_banks, joint, read
        from .reader_compose_eval import dependency, infer

        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(7615)
            for packet in (True, False):
                net = Composer(packet, 32, 64, 4, 8)
                with self.assertRaisesRegex(ValueError, "frozen"):
                    read(net, self.x, self.op)
                net.eval()
                native = read(net, self.x, self.op)
                reference = infer(net, self.x[:32], self.op[:32])
                self.assertTrue(all(torch.equal(native[k][:32], v) for k, v in reference.items()))
                banks = header_banks(net, "cpu")
                keys = codes(self.x, self.op, native["helper"][:, 1])
                for name, key in keys.items():
                    out = read(net, self.x, self.op, key=key, banks=banks)
                    compare_native(native, out, sham=name == "sham")
                    for _, indices in self.groups.values():
                        idx = indices[:, 0]
                        legacy = dependency(out, self.y, self.loc, idx)
                        cells = joint(out, self.loc, self.y, idx)
                        self.assertEqual(len(cells), 16)
                        self.assertEqual(sum(c["n"] for c in cells.values()), len(idx))
                        for source, part in (("native", slice(0, 2)), ("helper", slice(2, 4))):
                            for field in ("n", "exact"):
                                for bucket, bits in (("both", ("11",)), ("second_miss", ("10",)),
                                                     ("first_miss", ("00", "01"))):
                                    self.assertEqual(sum(c[field] for k, c in cells.items() if k[part] in bits),
                                                     legacy[source][bucket][field])
                banks[100][0, 0] += 1
                with self.assertRaisesRegex(ValueError, "Header depends"):
                    read(net, self.x, self.op, key=keys["correct"], banks=banks)
                self.assertFalse(net.layers[4]._forward_pre_hooks)
                replay = read(net, self.x, self.op)
                self.assertTrue(all(torch.equal(native[k], v) for k, v in replay.items()))
                replay["logits"][0, -1, 0] += .01
                with self.assertRaisesRegex(ValueError, "Sham"):
                    compare_native(native, replay, sham=True)
                replay["state"][1, 1, 0] += 1
                with self.assertRaisesRegex(ValueError, "First read"):
                    compare_native(native, replay)

    def test_contrast_counts_stops_and_whole_groups(self):
        from .reader_ba_bridge import codes, contrast, diagnostics, resample

        names, idx = self.groups["omitted"]
        keys = codes(self.x, self.op, self.loc[:, 0])
        exact = self.y[:, None].expand(-1, 4, -1).clone()
        loc = self.loc[:, (0, 0, 1, 1)]
        result = dict(outputs=exact, helper=loc, route=torch.nn.functional.one_hot(loc, 24))
        record = diagnostics(result, self.x, self.op, self.loc, self.y, idx, keys)
        self.assertEqual(record["joint"]["1111"], dict(n=12, exact=12))
        self.assertEqual(record["subsets"]["all"], dict(n=12, exact=12, wrong_oracle=0))
        self.assertEqual(record["payload_match"], dict(native=12, trace=12, shifted=0))
        self.assertEqual(sum(record["subsets"][s]["n"] for s in
                             ("correct_equals_start", "wrong_equals_start", "both_change")), 12)
        self.assertEqual(sum(record["subsets"][s]["n"] for s in ("fixed", "not_fixed")), 12)
        missed = dict(outputs=exact.clone())
        missed["outputs"][idx[0, names.index("order")], -1, 1] = 0
        counts = contrast(missed, result, self.y, idx, names)
        expected = dict(n=12, both=11, rescued=1, lost=0, flips=1)
        self.assertEqual(counts["groups"], expected)
        self.assertEqual(counts["views"]["order"], expected)
        self.assertEqual(counts["views"]["original"]["both"], 12)
        with self.assertRaisesRegex(ValueError, "48 validation"):
            resample(missed, result, idx, self.y)

    def test_table_resampling(self):
        from .reader_ba_bridge import resample

        y = torch.zeros(576*6, 2, dtype=torch.long)
        idx = torch.arange(len(y)).reshape(-1, 6)
        exact = dict(outputs=y[:, None])
        partial = dict(outputs=y[:, None].clone())
        partial["outputs"][idx[:12, 2], 0, 0] = 1
        gains = resample(partial, exact, idx, y)
        self.assertEqual(gains["delta"], 12)
        self.assertEqual(gains["lower"], 0)
        self.assertGreater(gains["upper"], 12)
        self.assertEqual(gains["upper"] % 12, 0)
        partial["outputs"][idx[:, 2], 0, 0] = 1
        self.assertEqual(resample(exact, partial, idx, y), dict(delta=-576, lower=-576, upper=-576))

    def test_require_native_replay_and_save_aggregates_only(self):
        import json
        from .reader_ba_bridge import panel
        from .reader_compose_eval import evaluate, prepare
        from sss.suites.ascii_school.reader_address import tables

        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(7614)
            net = Composer(True, 32, 64, 4, 8).eval()
            prepared = prepare({"practice": tables()["practice"][:1]}, False)
            expected = evaluate(net, prepared, "cpu", trace_dependency=True)["practice"]
            data = prepared["practice"]
            result = panel(net, data, expected)
            self.assertEqual(len(result["pairs"]), 15)
            self.assertEqual(result["arms"]["native"], result["arms"]["sham"])
            self.assertFalse(result["correct_minus"])
            comparison = result["pairs"]["native_to_sham"]["omitted"]
            self.assertEqual(comparison["groups"]["flips"], 0)
            self.assertEqual(comparison["groups"]["n"], 12)
            self.assertEqual(len(comparison["views"]), 6)
            raw = json.dumps(result, allow_nan=False)
            for field in ("outputs", "groups_mask", "logits_array", "requests"):
                self.assertNotIn(f'"{field}":', raw)
            with self.assertRaisesRegex(ValueError, "Incomplete validation"):
                panel(net, data, expected, validation=True)
            expected["cells"]["omitted"]["groups"][0] ^= 1
            with self.assertRaisesRegex(ValueError, "Native replay"):
                panel(net, data, expected)
