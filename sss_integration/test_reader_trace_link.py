"""Structural tests. Only the second auxiliary location score may change."""

import unittest
import torch

from .reader_compose import Composer, encode, loss
from .reader_trace_link import MODES, second_trace
from .test_reader_visibility import examples


def pair(group):
    # In this diagnostic the first row is physically first. Both candidate
    # rows are unchanged and strictly later. The first hop has a different key.
    requests = group.requests[:2]
    a, b = (r.trace() for r in requests)
    if a[0] != 0 or b[0] != 0 or a[1] == b[1] or not {a[1], b[1]} <= set(group.fixed()):
        raise ValueError("Need changed first read and two unchanged candidate rows")
    return encode(requests, "cpu")


def inspect(net, group):
    """Evaluate changes in relative scores and derivatives without teacher forcing."""
    x, op, _, loc, _ = pair(group)
    a, b = loc[:, 1].tolist()
    stages = net(x, op)
    states = stages[0][3]
    totals = []
    for stage in (2, 3):
        checks = {}
        for mode in MODES:
            scored = second_trace(net, stages, mode)
            scores = scored[stage][1][:, :, 2]
            margin = scores[:, a] - scores[:, b]
            grad, = torch.autograd.grad(margin[0], states, retain_graph=True)
            # The margin for example zero cannot depend on the edited record
            # in the other example except in the deliberate shift control.
            edited = grad[:, 2:6].abs().amax(dim=(1, 2))
            change = (margin[1] - margin[0]).detach()
            if not torch.isfinite(torch.cat((edited, margin.detach()))).all():
                raise ValueError("Non-finite trace test")
            checks[mode] = (float(change), *edited.tolist())
        totals.append(checks)
    return totals


class SecondTrace(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups = examples()
        with torch.random.fork_rng(devices=[]):
            torch.random.default_generator.manual_seed(7716)
            cls.net = Composer(True, 32, 64, 4, 8).double().eval()

    def test_handoff_and_wrong_source(self):
        for group in self.groups:
            for block in inspect(self.net, group):
                shift, left, right = block["shift"]
                change, first, second = block["linked"]
                self.assertNotAlmostEqual(change, 0., places=12)
                self.assertAlmostEqual(change, -shift, places=12)
                self.assertGreater(first, 0.)
                self.assertEqual(second, 0.)
                self.assertGreater(right, 0.)
                self.assertEqual(left, 0.)
                self.assertEqual(block["detached"], (change, 0., 0.))
                self.assertEqual(block["local"], (0., 0., 0.))
                self.assertEqual(block["zero"], block["local"])
                for value in block["offset"]:
                    self.assertAlmostEqual(value, 0., places=12)

    def test_shared_parameters_and_outputs(self):
        x, op, y, loc, match = pair(self.groups[0])
        net = self.net
        stages = net(x, op, y[:, 0])
        snapshots = [t.detach().clone() for _, t, _, _ in stages]
        params = list(net.parameters())
        prior = net.state_dict().keys()
        self.assertIs(second_trace(net, stages), stages)
        for mode in MODES:
            readings = second_trace(net, stages, mode)
            for i, (old, new) in enumerate(zip(stages, readings, strict=True)):
                for j in (0, 2, 3):
                    self.assertIs(new[j], old[j])
                self.assertTrue(torch.equal(old[1], snapshots[i]))
                self.assertTrue(torch.equal(old[1][:, :, :2], new[1][:, :, :2]))
                if i < 2 or mode in ("local", "zero"):
                    self.assertTrue(torch.equal(old[1], new[1]))
                if mode == "offset":
                    torch.testing.assert_close(new[1][:, :, 2].softmax(1), old[1][:, :, 2].softmax(1))
            normal, answer, *_ = loss(readings, y, loc, match, "correct")
            disabled, *_ = loss(readings, y, loc, match, "off")
            self.assertTrue(torch.equal(disabled, answer))
            grad, = torch.autograd.grad(normal, net.trace.weight, retain_graph=True)
            self.assertTrue(torch.isfinite(grad).all() and grad[2].abs().sum() > 0)
        self.assertEqual(prior, net.state_dict().keys())
        self.assertEqual(list(map(id, params)), list(map(id, net.parameters())))

    def test_previous_output_cannot_leak(self):
        x, op, y, *_ = pair(self.groups[1])
        for net in (self.net, self.sequence()):
            def read(previous):
                return second_trace(net, net(x, op, previous), "linked")
            old = read(y[:, 0])
            other = read((y[:, 0]+1) % 32)
            bare = read(None)
            for a, b, c in zip(old, other, bare, strict=True):
                self.assertTrue(torch.equal(a[3][:, :99], b[3][:, :99]))
                self.assertTrue(torch.equal(a[1], b[1]))
                torch.testing.assert_close(a[1], c[1], atol=1e-11, rtol=1e-11)
            self.assertFalse(torch.equal(old[-1][0][:, 1], other[-1][0][:, 1]))

    def sequence(self):
        with torch.random.fork_rng(devices=[]):
            result = Composer(False, 32, 64, 4, 8).double().eval()
        result.load_state_dict(self.net.state_dict())
        return result

    def test_invalid_and_singleton(self):
        x, op, *_ = pair(self.groups[2])
        one = self.net(x[:1], op[:1])
        self.assertEqual(len(second_trace(self.net, one, "linked")), 4)
        for source, mode in [(one, "shift"), (one, "unknown"), (one[:-1], "linked")]:
            with self.assertRaises(ValueError):
                second_trace(self.net, source, mode)
        bad = list(one)
        bad[1] = (*one[1][:3], one[1][3][:, :98])
        with self.assertRaises(ValueError):
            second_trace(self.net, bad, "linked")


@torch.inference_mode()
def changed_margins(net, group, threshold=1e-6):
    """Compare the two unchanged candidates at their original row positions."""
    first = group.requests[0].trace()[1]
    reference = None
    totals = [dict(edited=0, local=0, offset=0, linked=0, order_flips=0) for _ in range(2)]
    for r in group.requests:
        _, second = r.trace()
        x, op, *_ = encode([r], "cpu")
        stages = net(x, op)
        values = {m: second_trace(net, stages, m) for m in ("local", "offset", "linked")}
        if reference is None:
            reference = values
            continue
        if first == second:
            raise ValueError("Candidate did not change")
        for j, counts in enumerate(totals, 2):
            counts["edited"] += 1
            for mode, current in values.items():
                def difference(seq):
                    scores = seq[j][1][0, :, 2]
                    if not torch.isfinite(scores).all():
                        raise ValueError("Nonfinite score")
                    return float(scores[first]) - float(scores[second])
                a, b = difference(reference[mode]), difference(current)
                counts[mode] += int(abs(a-b) > threshold)
                if mode == "linked":
                    counts["order_flips"] += int(a*b < 0 and min(abs(a), abs(b)) > threshold)
    return totals


def full_probe():
    """Optional 30M forward checks and a single BA margin derivative test on CPU."""
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(7716)
        net = Composer(True).float().eval()
    if sum(p.numel() for p in net.parameters()) != 30_451_712:
        raise ValueError("Expected reference width")
    groups = examples()
    for group in groups:
        print(group.requests[0].ops, changed_margins(net, group), flush=True)
    group, = [g for g in groups if g.requests[0].ops == (1, 0)]
    x, op, _, loc, _ = pair(group)
    a, b = loc[:, 1].tolist()
    readings = net(x, op)
    for mode in MODES:
        scores = second_trace(net, readings, mode)[2][1][0, :, 2]
        grad, = torch.autograd.grad(scores[a]-scores[b], readings[0][3], retain_graph=True)
        edited = grad[:, 2:6].abs().amax(dim=(1, 2))
        if not torch.isfinite(edited).all():
            raise ValueError("Nonfinite derivative")
        print("BA block six", mode, *edited.tolist(), flush=True)


if __name__ == "__main__":
    torch.set_num_threads(1)
    full_probe()
