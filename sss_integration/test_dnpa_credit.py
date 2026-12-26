"""Correctness fixtures for exact multi-consumer packet credit."""

import unittest

import torch

from sss_integration.dnpa_credit import DependencyManifest, exact_credit, shared_loss_credit


class PacketCreditTests(unittest.TestCase):
    def setUp(self):
        self.dtype = torch.float64
        self.a = torch.tensor([[1.0, -2.0, 0.5], [0.3, 1.2, -0.7]], dtype=self.dtype)
        self.b = torch.tensor([[0.2, 0.4, -1.0], [-1.5, 0.1, 0.8]], dtype=self.dtype)
        self.ta = torch.tensor([0.5, -0.2], dtype=self.dtype)
        self.tb = torch.tensor([-0.7, 0.4], dtype=self.dtype)
        self.manifest = DependencyManifest(("first", "second"))

    def losses(self, packet):
        return ((self.a @ packet - self.ta).square().sum() / 2,
                (self.b @ packet - self.tb).square().sum() / 2)

    def test_two_consumer_packet_gradient_sums_each_once(self):
        packet = torch.tensor([0.4, -0.6, 1.1], dtype=self.dtype, requires_grad=True)
        first, second = self.losses(packet)
        expected_first = self.a.T @ (self.a @ packet - self.ta)
        expected_second = self.b.T @ (self.b @ packet - self.tb)
        expected = expected_first + expected_second
        credit = exact_credit(packet, self.manifest, (("first", first), ("second", second)))
        full = torch.autograd.grad(first + second, packet)[0]
        torch.testing.assert_close(credit, expected, rtol=1e-12, atol=1e-12)
        torch.testing.assert_close(credit, full, rtol=1e-12, atol=1e-12)
        self.assertFalse(torch.allclose(credit, expected_first))
        self.assertFalse(torch.allclose(credit, expected_first + 2 * expected_second))
        self.assertFalse(credit.requires_grad)
        self.assertIsNone(packet.grad)

    def test_producer_vjp_matches_full_backward_and_finite_difference(self):
        weights = torch.tensor([[0.2, -0.4], [0.5, 0.8], [-0.3, 0.7]],
                               dtype=self.dtype, requires_grad=True)
        source = torch.tensor([1.3, -0.9], dtype=self.dtype)
        packet = torch.tanh(weights @ source)
        first, second = self.losses(packet)
        credit = exact_credit(packet, self.manifest, (("first", first), ("second", second)))
        reverse = exact_credit(packet, self.manifest, (("second", second), ("first", first)))
        torch.testing.assert_close(credit, reverse, rtol=1e-12, atol=1e-12)
        local = torch.autograd.grad(packet, weights, grad_outputs=credit, retain_graph=True)[0]
        full = torch.autograd.grad(first + second, weights)[0]
        torch.testing.assert_close(local, full, rtol=1e-12, atol=1e-12)
        epsilon = 1e-6
        numerical = torch.empty_like(weights)
        with torch.no_grad():
            for index in range(weights.numel()):
                plus, minus = weights.detach().clone(), weights.detach().clone()
                plus.view(-1)[index] += epsilon
                minus.view(-1)[index] -= epsilon
                lp = sum(self.losses(torch.tanh(plus @ source)))
                lm = sum(self.losses(torch.tanh(minus @ source)))
                numerical.view(-1)[index] = (lp - lm) / (2 * epsilon)
        torch.testing.assert_close(local, numerical, rtol=1e-7, atol=1e-9)

    def test_missing_duplicate_and_unexpected_consumer_are_rejected(self):
        packet = torch.tensor([0.4, -0.6, 1.1], dtype=self.dtype, requires_grad=True)
        first, _ = self.losses(packet)
        with self.assertRaisesRegex(ValueError, "Missing or unexpected"):
            exact_credit(packet, self.manifest, (("first", first),))
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            exact_credit(packet, self.manifest, (("first", first), ("first", first * 1)))
        with self.assertRaisesRegex(ValueError, "Missing or unexpected"):
            exact_credit(packet, self.manifest, (("first", first), ("other", first * 1)))
        unrelated = torch.tensor(1.0, dtype=self.dtype, requires_grad=True)
        with self.assertRaisesRegex(ValueError, "Missing"):
            exact_credit(packet, self.manifest, (("first", first), ("second", unrelated)))

    def test_opposite_consumers_cancel_but_are_both_present(self):
        packet = torch.tensor([0.4, -0.6, 1.1], dtype=self.dtype, requires_grad=True)
        positive, negative = packet.square().sum(), -packet.square().sum()
        credit = exact_credit(packet, self.manifest, (("second", negative), ("first", positive)))
        torch.testing.assert_close(credit, torch.zeros_like(packet), rtol=0, atol=0)
        with self.assertRaisesRegex(ValueError, "Missing or unexpected"):
            exact_credit(packet, self.manifest, (("first", positive),))

    def test_manifest_is_immutable_and_duplicate_ids_are_rejected(self):
        with self.assertRaises(ValueError):
            DependencyManifest(("same", "same"))
        with self.assertRaises(AttributeError):
            self.manifest.consumers = ("changed",)

    def test_shared_loss_detached_consumers_match_full_producer_backward(self):
        weights = torch.tensor([[0.2, -0.4], [0.5, 0.8], [-0.3, 0.7]],
                               dtype=self.dtype, requires_grad=True)
        source = torch.tensor([1.3, -0.9], dtype=self.dtype)
        packet = torch.tanh(weights @ source)
        first = packet.detach().clone().requires_grad_()
        second = packet.detach().clone().requires_grad_()
        shared = ((self.a @ first + self.b @ second - self.ta).square().sum() / 2)
        named = (("first", first), ("second", second))
        credit = shared_loss_credit(packet, self.manifest, named, shared)
        local = torch.autograd.grad(packet, weights, grad_outputs=credit, retain_graph=True)[0]
        full_loss = ((self.a @ packet + self.b @ packet - self.ta).square().sum() / 2)
        full = torch.autograd.grad(full_loss, weights)[0]
        torch.testing.assert_close(local, full, rtol=1e-12, atol=1e-12)
        reverse = shared_loss_credit(packet, self.manifest, tuple(reversed(named)), shared)
        torch.testing.assert_close(credit, reverse, rtol=0, atol=0)
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            shared_loss_credit(packet, self.manifest, (("first", first), ("first", second)), shared)
        with self.assertRaisesRegex(ValueError, "Missing or unexpected"):
            shared_loss_credit(packet, self.manifest, (("first", first),), shared)
        with self.assertRaisesRegex(ValueError, "Missing or unexpected"):
            shared_loss_credit(packet, self.manifest, (("first", first), ("other", second)), shared)
        alias = packet.detach().requires_grad_()
        with self.assertRaisesRegex(ValueError, "share storage"):
            shared_loss_credit(packet, self.manifest, (("first", alias), ("second", second)), shared)

    def test_shared_loss_opposite_contributions_cancel(self):
        packet = torch.tensor([0.4, -0.6, 1.1], dtype=self.dtype, requires_grad=True)
        first = packet.detach().clone().requires_grad_()
        second = packet.detach().clone().requires_grad_()
        shared = (first - second).sum()
        credit = shared_loss_credit(packet, self.manifest, (("first", first), ("second", second)), shared)
        torch.testing.assert_close(credit, torch.zeros_like(packet), rtol=0, atol=0)


if __name__ == "__main__":
    unittest.main()
