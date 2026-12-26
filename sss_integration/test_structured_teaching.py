from collections import Counter
import unittest
from unittest.mock import patch

import torch

from sss.suites.ascii_school.structured_teaching import panels, RELEVANT, NUISANCE, copy_group
from .structured_teaching import Learner, batch, objective


class Teaching(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups = panels(24, 24)

    def test_balanced_oracle(self):
        for name, groups in self.groups.items():
            originals = [g["original"] for g in groups]
            self.assertEqual(sorted(x.support() for x in originals), list(range(24)))
            self.assertEqual(sorted(Counter(x.value for x in originals).values()), [2]*12)
            for row in groups:
                if name == "validation":
                    self.assertEqual(set(row), {"original", *RELEVANT, *NUISANCE})
                for edit, x in row.items():
                    self.assertEqual(len(x.tokens()), 99)
                    self.assertEqual(x.value != row["original"].value, edit in RELEVANT)
                    self.assertEqual(x.rows[x.support()][3], x.value)
                    for e in copy_group(x).values():
                        self.assertEqual(e.support(), 0)

    def test_credit_teacher_and_causality(self):
        items = [x["original"] for x in self.groups["practice"][:4]]
        x, y, support, matches = batch(items, "cpu")
        for packet in (False, True):
            torch.manual_seed(7301)
            net = Learner(packet, 32, 64, 4, 4)
            a = net(x, y[:, 0])
            b = net(x, y[:, 0].roll(1, 0))
            for left, right in zip(a, b, strict=True):
                torch.testing.assert_close(left[0][:, 0], right[0][:, 0])
                torch.testing.assert_close(left[1], right[1])
            for teach in (False, True):
                net.zero_grad(set_to_none=True)
                objective(net(x, y[:, 0]), y, support, matches, teach)[0].backward()
                self.assertEqual(bool(net.trace.weight.grad.abs().sum()), teach)
                self.assertTrue(all(block.qkv.weight.grad.norm() > 0 for block in net.layers))
            with self.assertRaisesRegex(ValueError, "Diagnostic"):
                net(x, patch=torch.zeros(4, 24))

    def test_packet_state_is_row_local(self):
        row = self.groups["validation"][0]
        x, *_ = batch([row["original"], row["irrelevant"]], "cpu")
        net = Learner(True, 32, 64, 4, 4)
        source = row["original"].support()
        for _, _, attention, state in net(x):
            self.assertEqual(attention.shape, (2, 24))
            torch.testing.assert_close(attention.sum(1), torch.ones(2))
            torch.testing.assert_close(state[0, 5+4*source], state[1, 5+4*source])

    def test_release_only_changes_gradient_lifetime(self):
        from .dnpa_regularization import full_match
        from .structured_smoke import restart, train
        data = batch([g["original"] for g in self.groups["practice"][:8]], "cpu")
        states = []
        for release in ("0", "1"):
            with patch.dict("os.environ", SSS_RELEASE_GRADS=release):
                torch.manual_seed(7411)
                model = Learner(True, 32, 64, 4, 4)
                model.taught = True
                opt = torch.optim.AdamW(model.parameters(), foreach=False)
                proof = restart(model, opt, [data, data], "cpu")
                losses = [train(model, opt, data) for _ in range(3)]
                self.assertEqual(all(p.grad is None for p in model.parameters()), release == "1")
                states.append((proof, model.state_dict(), opt.state_dict(), losses, torch.get_rng_state()))
        self.assertTrue(full_match(*states))

    def test_validation_smoke(self):
        from .structured_smoke import run
        for cell in ("packet_on", "sequence_off"):
            row = run(cell, self.groups, "cpu", mini=True)
            for event in row["rounds"]:
                self.assertEqual(event["controls"]["oracle"]["groups"], 24)
                self.assertEqual(event["negative"]["blind"]["groups"], 0)
                self.assertEqual(len(event["stages"]), 2)
                self.assertEqual(event["controls"]["dynamic_wrong"]["edits"]["needed"]["flips"], 24)

    def test_diversity_schedule(self):
        from .structured_calibration import order
        a, b = [order(7310, flag) for flag in (False, True)]
        self.assertEqual(a[:768], b[:768])
        self.assertEqual(a, [i % 768 for i in b])
        self.assertEqual(sorted(b), list(range(6144)))
        data = panels(24, 24, extra=24)
        self.assertEqual(data["practice"][:24], self.groups["practice"])
        self.assertEqual(data["validation"], self.groups["validation"])
        self.assertEqual(len(data["practice"]), 48)

    def test_two_keys_two_relations(self):
        from sss.suites.ascii_school.structured_selection import restrict
        for name, groups in restrict(self.groups).items():
            self.assertEqual(Counter(g["original"].support() for g in groups), {i: 6 for i in range(4)})
            for g in groups:
                item = g["original"]
                self.assertEqual(len(item.tokens()), 19)
                self.assertEqual(len({r[:2] for r in item.rows}), 4)
                if name == "validation":
                    self.assertEqual(g["key"].rows, g["relation"].rows)
                    self.assertEqual({k for k, v in g.items() if v.value != item.value}, set(RELEVANT))
