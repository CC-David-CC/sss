import unittest

import torch

from sss.suites.ascii_school.dnpa_pairs import table, Table
from .dnpa_route_train import ARMS, Routing, route_weight
from .dnpa_route_probe import routing_checks
from .dnpa_student import Student, batch


class RouteTest(unittest.TestCase):
    def test_trainability_and_annealing(self):
        rows = [table("practice", 24000 + i) for i in range(12)]
        data = batch(rows, "cpu")
        state = Student().state_dict()
        for arm in ARMS:
            run = Routing(6201, arm, state, "cpu")
            run.update(data)
            changed = {k.split(".")[0] for k, v in run.model.state_dict().items()
                       if not torch.equal(state[k], v)}
            expected = {"entity", "rel", "match"}
            if arm.split("_")[0] in ("decoder", "joint"):
                expected.update(("position", "token", "decoder"))
            if arm.split("_")[0] in ("producer", "joint"):
                expected.update(("digit", "producer"))
            self.assertEqual(changed, expected)
            self.assertEqual(route_weight(arm, 96), 0. if arm.endswith("_ce0") else 1.)
            self.assertEqual(route_weight(arm, 144), 0. if arm.endswith("_ce0") else .5)
            self.assertEqual(route_weight(arm, 192), 0.)
            self.assertEqual(route_weight(arm, 384), 0.)

    def test_long_query_and_ignored_supervision(self):
        rows = []
        for i in range(12):
            base = table("heldout", i)
            rows.append(Table(base.facts, base.start, tuple((0,) * (3 + i % 2) + (r,) for r in (0, 1))))
        data = batch(rows, "cpu")
        net = Student()
        checks = routing_checks(net, data)
        self.assertEqual(checks["active"], [24, 24, 24, 24, 12])
        path, _ = net.route(data["facts"], data["start"], data["paths"], "fixed")
        self.assertTrue(torch.equal(path.argmax(-1).masked_fill(data["paths"] < 0, -1), data["truth"]))
        for arm, step in (("joint_ce0", 0), ("joint", 191)):
            x, y = [Routing(6201, arm, net.state_dict(), "cpu") for _ in range(2)]
            x.step = y.step = step
            x.update(data)
            y.update(dict(data, truth=data["truth"].roll(1, 0)))
            for a, b in zip(x.model.parameters(), y.model.parameters(), strict=True):
                self.assertTrue(torch.equal(a, b))


class TokenTests(unittest.TestCase):
    def test_causal_prefix_and_no_answer_in_generation(self):
        from .dnpa_tokens import TokenModel, encode
        from .dnpa_probe import identity
        from sss.suites.ascii_school.chat import ASSISTANT, PAD
        torch.manual_seed(29)
        model = TokenModel().eval()
        data = [table("practice", 24000)]
        x, end, y = encode(data, "cpu")
        self.assertEqual(x.shape, (2, 384))
        self.assertTrue((x[:, int(end[0]) + 1:] == PAD).all())
        self.assertEqual(int(x[0, end[0]]), ASSISTANT)
        before = identity(model)
        with torch.no_grad():
            ref = model.teacher(x, end, y)
            other = model.teacher(x, end, y.roll(1, 1))
            torch.testing.assert_close(ref[:, 0], other[:, 0])
            self.assertTrue((model.greedy(x, end)[:, 0] == ref[:, 0].argmax(-1)).all())
        self.assertEqual(before, identity(model))
