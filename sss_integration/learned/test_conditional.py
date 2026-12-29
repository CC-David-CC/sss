"""Matched training and evaluation checks. Requires a CPU PyTorch installation."""

from dataclasses import replace
from pathlib import Path
import tempfile
import unittest

import torch

from . import conditional as c


class ConditionalLearning(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c.configure()
        cls.practice = c.symbolic("practice")
        cls.fresh = c.symbolic("fresh")

    def test_only_key_and_rule(self):
        group = next(c.kc.groups("fresh"))
        for name, case in group.items():
            k = case.target()[0]
            row = torch.tensor(c.features(case.rule, k))
            i = c.kc.VIEWS.index(name)
            self.assertTrue(torch.equal(self.fresh.x[i], row))
            for mode in ("real", "denied", "shifted"):
                self.assertEqual(self.fresh.intervene(mode)[i].tolist(), c.features(case.rule, k, mode))
        # Withhold only the selector's key for the two fact counterfactuals.
        missing = self.fresh.intervene("denied")
        self.assertTrue(torch.equal(missing[0], missing[1]) and torch.equal(missing[1], missing[2]))
        self.assertFalse(torch.equal(self.fresh.x[0], self.fresh.x[1]))
        self.assertNotEqual(self.fresh.action[0], self.fresh.action[1])
        self.assertEqual(self.fresh.action[0], self.fresh.action[2])
        self.assertTrue(torch.equal(self.fresh.x[0], self.fresh.x[5]))
        self.assertTrue(torch.equal(self.fresh.x[0], self.fresh.x[7]))
        with self.assertRaises(ValueError):
            c.features(group["base"].rule, None)

    def test_labels_are_separate(self):
        data = self.practice
        triples = data.x[:, :36].view(-1, 12, 3)
        self.assertTrue((triples[:, :, 0].sum(1) == 1).all())
        self.assertTrue((triples[:, :, 1:].sum(1) == 6).all())
        row = (triples[:, :, :1] * triples[:, :, 1:]).sum(1).argmax(1)
        self.assertTrue(torch.equal(row, data.position))
        labels = data.x[:, 36:].reshape(-1, 2, 2)[torch.arange(len(row)), row].argmax(1)
        self.assertTrue(torch.equal(labels, data.action))
        self.assertEqual(int(data.action.sum()), 768)
        # Flipping stored labels cannot change model inputs.
        flipped = replace(data, action=1-data.action, position=1-data.position)
        self.assertTrue(torch.equal(data.intervene("real"), flipped.intervene("real")))

    def test_layouts(self):
        for layout in c.LAYOUTS:
            net, _ = c.start(layout, 8212)
            self.assertEqual(sum(x.numel() for x in net.parameters()), 2377)
            a, h = net(self.fresh.x[:16])
            self.assertEqual(a.shape, (16, 2))
            self.assertEqual(h.shape, a.shape)
            if layout == "aligned":
                # Every consistent ID permutation should preserve both heads.
                x = self.fresh.x[:48]
                y = torch.cat((x[:, :36].view(-1, 12, 3).roll(5, 1).flatten(1), x[:, 36:]), 1)
                for one, other in zip(net(x), net(y)):
                    torch.testing.assert_close(one, other, atol=1e-6, rtol=1e-5)
        with self.assertRaises(ValueError):
            c.Selector("unknown")

    def test_lesson_and_withdrawal(self):
        for a, b in zip(c.lesson(8212, 96), c.lesson(8212, 384), strict=True):
            self.assertTrue(torch.equal(a, b[:96]))
        order, mix = c.lesson(8212, 192)
        for block in order.chunk(2):
            self.assertTrue(torch.equal(block.flatten().sort().values, torch.arange(1536)))
        self.assertTrue((mix.sort(1).values == torch.arange(16)).all())
        self.assertFalse(torch.equal(order, c.lesson(8213, 192)[0]))
        for arm in ("fade", "shuffled"):
            self.assertEqual([c.weight(arm, i) for i in (1, 3072, 4608, 6144, 12288, 49152)],
                             [1, 1, .5, 0, 0, 0])
        for i in c.STEPS[1:]:
            self.assertEqual(c.weight("action", i), 0)
            self.assertEqual(c.weight("always", i), 1)
        with self.assertRaises(ValueError):
            c.lesson(8212, 97)

    def test_only_practice_and_identical_restart(self):
        seq = c.lesson(8213, 192)
        for layout in c.LAYOUTS:
            spec = c.settings(layout, 8213, "shuffled")
            model, opt = c.start(layout, 8213)
            before = c.identity(model)
            with self.assertRaises(ValueError):
                c.train(model, opt, self.fresh, seq, "shuffled", 0, 96)
            c.train(model, opt, self.practice, seq, "shuffled", 0, 96)
            self.assertNotEqual(before, c.identity(model))
            with tempfile.TemporaryDirectory() as d:
                path = Path(d)/"state"
                c.save(path, spec, 96, model, opt)
                with self.assertRaises(FileExistsError):
                    c.save(path, spec, 96, model, opt)
                with self.assertRaises(ValueError):
                    c.restore(path, dict(spec, arm="always"), 96)
                with self.assertRaises(ValueError):
                    c.restore(path, spec, 192)
                other, state = c.restore(path, spec, 96)
                c.train(model, opt, self.practice, seq, "shuffled", 96, 192)
                c.train(other, state, self.practice, seq, "shuffled", 96, 192)
                self.assertEqual(c.identity(model), c.identity(other))

    def test_zero_weight_and_shuffle(self):
        seq = c.lesson(8212, 96)
        original = self.practice
        flipped = replace(original, position=1-original.position)
        hashes = []
        for arm, data in (("action", original), ("action", flipped), ("always", original),
                          ("fade", original), ("shuffled", original)):
            net, opt = c.start("flat", 8212)
            c.train(net, opt, data, seq, arm, 0, 96)
            hashes.append(c.identity(net))
        self.assertEqual(hashes[0], hashes[1])
        self.assertEqual(hashes[2], hashes[3])
        self.assertEqual(len(set(hashes)), 3)

    def test_retention_needs_the_same_anchors(self):
        before = torch.zeros(96, dtype=torch.bool)
        before[:48] = True
        after = before.roll(8)
        self.assertEqual(c.change(before, after), dict(retained=40, gained=8, lost=8,
                                                      neither=40, per_episode=[40]))
        with self.assertRaises(ValueError):
            c.change(before, after[:48])
        net, _ = c.start("flat", 8213)
        summary, mask = c.evaluate(net, self.fresh, "denied")
        self.assertEqual(summary["both"]["switch"], 0)
        self.assertFalse(mask.any())
        self.assertEqual(summary["answers"], 1536)
