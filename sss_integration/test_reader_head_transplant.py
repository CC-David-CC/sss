"""Deterministic software controls. No checkpoint, task scores or training."""

import unittest
from unittest.mock import patch

import torch

from . import reader_head_transplant as assay
from .dnpa_probe import identity
from .reader_compose import Composer, encode


def examples(ops):
    rows = tuple((k, 12+o, d, d+14) for k in range(12) for o in range(2)
                 for d in [(k+o+2) % 12])
    return [assay.Request(t, k, ops) for k in (0, 1, 11) for t in (rows, rows[::-1])]


class Weights(unittest.TestCase):
    def test_partial_mass_and_non_rows(self):
        keep = torch.tensor([[[.1, .6, .2, .1], [.5, .2, .2, .1]]])
        give = torch.tensor([[[.3, .2, .4, .1], [.0, .2, .0, .8]]])
        mask = torch.tensor([True, False, True, False])
        left, right = keep.clone(), give.clone()
        used, report = assay.preferences(keep, give, mask)
        self.assertTrue(torch.equal(used[..., ~mask], keep[..., ~mask]))
        self.assertTrue(torch.allclose(used[0, 0, mask], torch.tensor([.9/7, 1.2/7])))
        self.assertTrue(torch.equal(used[0, 1], keep[0, 1]))
        self.assertEqual([report[k] for k in ("zero_recipient", "zero_donor", "unchanged_zero")],
                         [0, 1, 1])
        self.assertTrue(torch.equal(left, keep) and torch.equal(right, give))

    def test_zero_combinations(self):
        p = torch.tensor([[[.0, .0, 1.], [.4, .2, .4], [.0, .0, 1.]]], dtype=torch.float64)
        out, report = assay.preferences(p, p.roll(1, 1), torch.tensor([True, True, False]))
        self.assertTrue(torch.equal(out, p))
        self.assertEqual(report, dict(zero_recipient=2, zero_donor=2, unchanged_zero=3,
                                      max_error=0.))

    def test_self_matches_partial_heads_exactly(self):
        for dtype in (torch.float32, torch.float64):
            x = torch.arange(144, dtype=dtype).reshape(2, 3, 24).softmax(-1)
            used, report = assay.preferences(x, x.clone(), torch.arange(24) % 2 == 0)
            self.assertTrue(torch.equal(x, used))
            self.assertEqual(report["max_error"], 0.)

    def test_rotate_heads_and_rows_separately(self):
        x = torch.tensor([[[1., 0., 0.], [0., 0., 1.]]])
        mask = torch.ones(3, dtype=torch.bool)
        swapped, _ = assay.preferences(x, x, mask, "heads")
        self.assertTrue(torch.equal(swapped, x.flip(1)))
        shuffled, _ = assay.preferences(x, x, mask, "rows")
        self.assertEqual(shuffled.argmax(-1).tolist(), [[1, 1]])
        self.assertTrue(torch.equal(shuffled.sum(-1), x.sum(-1)))

    def test_bad_vectors_and_controls_rejected(self):
        x = torch.tensor([[[.5, .25, .25]]])
        mask = torch.ones(3, dtype=torch.bool)
        for bad in (x*0, x*2, x[..., :2], x.long(), x.double(), x*float("nan"),
                    x*float("inf"), torch.tensor([[[.75, -.25, .5]]])):
            with self.assertRaises(ValueError):
                assay.preferences(x, bad, mask)
        for bad in (mask.long(), ~mask, mask[:2]):
            with self.assertRaises(ValueError):
                assay.preferences(x, x, bad)
        for mode in ("heads", "missing"):
            with self.assertRaises(ValueError):
                assay.preferences(x, x, mask, mode)

    def test_rank_ties_and_stop_are_independent(self):
        w = torch.tensor([[.5, .5], [.3, .7]])
        loc = torch.zeros((2, 2), dtype=torch.long)
        actual = torch.tensor([[16, 27], [17, 27]])
        other = torch.tensor([[19, 27], [20, 27]])
        obs = dict(outputs=torch.tensor([[[16, 26]], [[20, 27]]]),
                   route=w[:, None].expand(-1, 4, -1))
        before = assay._outcome(obs, w[:, None], loc, actual, other, [])
        self.assertEqual(before["first"]["rank"].tolist(), [1, 2])
        self.assertEqual(before["first"]["tied"].tolist(), [True, False])
        self.assertFalse(before["first"]["unique"].any())
        self.assertEqual(before["symbol"].tolist(), [True, False])
        self.assertEqual(before["stop"].tolist(), [False, True])
        self.assertFalse(before["exact"].any())
        self.assertEqual(before["follows_other"].tolist(), [False, True])
        after = dict(before, first=assay._rank(w.flip(-1), loc[:, 0]))
        change = assay.effects(before, after)
        self.assertEqual(change["rank_improved"], 1)
        self.assertEqual(change["first_by_exact"]["gained"]["neither"], 1)
        self.assertEqual(change["gained_both"], 0)

    def test_reject_broadcast_or_conflicting_labels(self):
        yes = torch.tensor([True, True])
        no = ~yes
        side = dict(unique=yes, rank=torch.ones(2))
        obs = dict(exact=yes, symbol=yes, stop=yes, follows_other=no, first=side, second=side)
        for edit in (dict(stop=yes[:1]), dict(stop=no), dict(follows_other=yes)):
            with self.assertRaises(ValueError):
                assay.effects(obs, dict(obs, **edit))

    def test_every_paired_outcome(self):
        a, b, c, d = [(torch.arange(16) & (1 << i)) != 0 for i in range(4)]

        def result(hit, correct):
            ranks = dict(rank=2-hit.long(), unique=hit)
            return dict(first=ranks, second=ranks, exact=correct, symbol=correct,
                        stop=correct, follows_other=~correct)
        contrasts = assay.effects(result(a, b), result(c, d))
        self.assertEqual(contrasts["n"], 16)
        self.assertEqual(contrasts["gained_both"], 1)
        self.assertTrue(all(n == 1 for row in contrasts["first_by_exact"].values()
                            for n in row.values()))


class FrozenPacket(unittest.TestCase):
    def setUp(self):
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(47)
            self.net = Composer(True, 32, 64, 4, 8).eval()

    def test_all_pairs_two_orders_and_adjacent_keys(self):
        initial, rng = identity(self.net), torch.get_rng_state()
        for i in (0, 1):
            for j in (0, 1):
                data = examples((i, j))
                scores = assay.compare(self.net, data)
                self.assertEqual(set(scores), {"native", "self", "sibling", "wrong_key",
                                               "heads", "rows", "first", "wrong_first"})
                self.assertTrue(scores["first"]["first"]["unique"].all())
                self.assertFalse(scores["wrong_first"]["first"]["unique"].any())
                for key in ("first", "second"):
                    for field in ("selected", "rank", "unique", "mass"):
                        self.assertTrue(torch.equal(scores["native"][key][field],
                                                    scores["self"][key][field]))
                for name, arm in scores.items():
                    self.assertEqual(len(arm["reports"]), 0 if name == "native" else 5)
                    for report in arm["reports"]:
                        self.assertEqual(report["unchanged_zero"], 0)
                        self.assertLess(report["max_error"], 1e-6)
                    paired = assay.effects(scores["native"], arm)
                    self.assertEqual(sum(sum(row.values())
                                         for row in paired["first_by_exact"].values()), len(data))
        self.assertTrue(torch.equal(rng, torch.get_rng_state()))
        self.assertEqual(identity(self.net), initial)
        self.assertTrue(all(p.grad is None for p in self.net.parameters()))

    @torch.inference_mode()
    def test_values_are_recipient_values_and_only_prompt_changes(self):
        x, op = encode(examples((1, 0)), "cpu")[:2]
        block = self.net.layers[3]
        observed = []

        def record(_, args, output):
            observed.append(output.detach().clone())

        state = []

        def inspect(_, args):
            state.append(args[0].clone())

        hook1 = block.qkv.register_forward_hook(record)
        hook2 = block.out.register_forward_pre_hook(inspect)
        try:
            _, own, _, _ = assay._decode(self.net, x, op)
            _, donor, _, _ = assay._decode(self.net, x, 25-op)
            observed.clear()
            state.clear()
            # Collect after the actual intervention by wrapping the projection.
            forward = block.out.forward
            received = []

            def save(t):
                received.append(t.clone())
                return forward(t)

            with patch.object(block.out, "forward", save):
                _, _, applied, _ = assay._decode(self.net, x, op, donor)
            self.assertEqual([v.size(1) for v in received], [99, 100, 100, 100, 100])
            for i, full in enumerate(received):
                projection = observed[i].view(len(x), full.size(1), 3, 4, 8)
                values = projection[:, 5:98:4, 2].transpose(1, 2)
                expected = (applied[i][..., None] * values).sum(2).flatten(1)
                self.assertTrue(torch.allclose(full[:, 98], expected, atol=1e-7, rtol=1e-5))
                self.assertTrue(torch.equal(full[:, :98], state[i][:, :98]))
                self.assertTrue(torch.equal(full[:, 99:], state[i][:, 99:]))
                self.assertTrue(torch.allclose(applied[i], donor[i]))
                self.assertFalse(torch.equal(own[i], applied[i]))
                self.assertFalse(torch.equal(full[:, 98], state[i][:, 98]))
        finally:
            hook2.remove()
            hook1.remove()

    def test_sibling_and_adjacent_donors_change_only_allowed_inputs(self):
        decode = assay._decode
        calls = []

        def spy(net, x, op, source=None, control="aligned"):
            reading = decode(net, x, op, source, control)
            calls.append((x, op, source, reading[1]))
            return reading

        with patch.object(assay, "_decode", spy):
            assay.compare(self.net, examples((1, 0)))
        x, op, _, own = calls[0]
        same, flip, _, sibling = calls[1]
        wrong, alt, _, adjacent = calls[2]
        self.assertTrue(torch.equal(x, same))
        self.assertTrue(torch.equal(x[:, 1:], wrong[:, 1:]))
        self.assertTrue(torch.equal(wrong[:, 0], (x[:, 0]+1) % 12))
        self.assertEqual(wrong[:, 0].tolist(), [1, 1, 2, 2, 0, 0])
        self.assertTrue((op == 12).all() and (flip == 13).all() and torch.equal(flip, alt))
        for tokens, instruction, _, _ in calls[3:]:
            self.assertTrue(torch.equal(tokens, x) and torch.equal(instruction, op))
        for i, donor in enumerate((own, sibling, adjacent, sibling, sibling), 3):
            self.assertIs(calls[i][2], donor)

    def test_failed_validation_removes_both_hooks(self):
        block = self.net.layers[3]
        x, op = encode(examples((1, 0)), "cpu")[:2]
        with torch.inference_mode(), self.assertRaises(ValueError):
            assay._decode(self.net, x, op, [torch.zeros((len(x), 4, 24))]*5)
        self.assertFalse(block.qkv._forward_hooks)
        self.assertFalse(block.out._forward_pre_hooks)
        assay.compare(self.net, examples((1, 0)))

    def test_fail_closed(self):
        ab = examples((0, 1))
        for group in ([], ab+examples((1, 1)), [assay.Request(ab[0].table, 0, (1,))],
                      [assay.Request(ab[0].table[:-1], 0, (1, 0))]):
            with self.assertRaises(ValueError):
                assay.compare(self.net, group)
        with self.assertRaises(ValueError):
            assay.compare(self.net.train(), ab)
        self.net.eval()
        self.net.packet = False
        with self.assertRaises(ValueError):
            assay.compare(self.net, ab)
