from dataclasses import replace
import unittest
from unittest.mock import patch

import torch
from torch.nn import functional as F

from sss.suites.ascii_school.dnpa_pairs import table
from . import dnpa_readers as readers
from .dnpa_student import Student, batch


class ReaderTests(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(81)
        self.anchor = Student().eval().requires_grad_(False)
        self.data = batch([table("practice", 36000+i) for i in range(8)], "cpu")

    def test_reconciliation_is_versioned_and_single_use(self):
        key = readers.Edge("a", 4, 9, "first")
        pred = torch.tensor([2., -1.])
        actual = -pred
        ledger = readers.Reconciliation(key, pred)
        for field, value in (("execution", "b"), ("version", 5), ("packet", 8), ("consumer", "second")):
            with self.assertRaises(ValueError):
                ledger.settle(replace(key, **{field: value}), actual)
        self.assertTrue(torch.equal(pred + ledger.settle(key, actual), actual))
        with self.assertRaises(ValueError):
            ledger.settle(key, actual)

    def test_different_pending_label_cannot_change_early_update(self):
        altered = dict(self.data, answer=self.data["answer"].clone())
        altered["answer"][:, 1] = altered["answer"][:, 0]
        consume = readers.consume
        for arm in readers.ARMS:
            x, y = [readers.Experiment(6201, arm, self.anchor, "cpu") for _ in range(2)]
            for model in (x, y):
                for _ in range(2):
                    model.update(self.data)
            prior = x.up[0].detach().clone()
            seen = []
            def record(*args):
                seen.append(torch.equal(prior, x.up[0]))
                return consume(*args)
            with patch.object(readers, "consume", record):
                result = x.update(self.data)
            y.update(altered)
            early = arm not in ("exact", "delayed")
            self.assertEqual(seen, [True, not early])
            self.assertEqual(result["early"], early)
            self.assertEqual(all(torch.equal(a, b) for a, b in zip(x.up, y.up, strict=True)),
                             arm != "exact")
            if arm == "delayed":
                self.assertFalse(torch.equal(x.queue[0], y.queue[0]))
                x.update(self.data)
                y.update(self.data)
                self.assertFalse(torch.equal(x.up[0], y.up[0]))

    def test_full_loss_matches_independent_readers(self):
        data = self.data
        run = readers.Experiment(6201, "exact", self.anchor, "cpu")
        model = run.net
        packet = model.produce(data["facts"])
        _, w = model.route(data["facts"], data["start"], data["paths"], "ste")
        logits = model.teacher(w @ packet, data["answer"])
        loss = F.cross_entropy(logits.flatten(0, -2), data["answer"].flatten())
        reference, = torch.autograd.grad(loss, packet)
        pieces = [readers.consume(model, packet, data["facts"], data["start"],
                  data["paths"][:, i], data["answer"][:, i])[0] for i in range(2)]
        torch.testing.assert_close(sum(pieces) / (2 * len(packet)), reference, atol=1e-8, rtol=1e-4)

    def test_restart_with_delayed_feedback(self):
        from copy import deepcopy
        from .dnpa_reader_train import restore, snapshot
        from .dnpa_regularization import full_match
        spec = dict(seed=6201, arm="delayed")
        x, y = [readers.Experiment(6201, "delayed", self.anchor, "cpu") for _ in range(2)]
        x.update(self.data)
        state = deepcopy(snapshot(x, spec))
        x.update(self.data)
        restore(y, state, spec, 1)
        y.update(self.data)
        self.assertTrue(full_match(snapshot(x, spec), snapshot(y, spec)))
        with self.assertRaises(ValueError):
            restore(y, state, spec, 2)
