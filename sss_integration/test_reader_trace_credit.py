"""Check trace credit on practice only. The full-width check is an explicit opt-in."""

import gc
import math
import unittest

import torch

from sss.suites.ascii_school.reader_compose import OMIT, training
from sss.suites.ascii_school.reader_substeps import batches, panels
from .dnpa_probe import identity
from .dnpa_regularization import full_match
from .reader_compose import encode
from .reader_substeps import initialized, verify_step
from .reader_substeps_compare import advance
from .reader_trace_credit import step
from .reader_trace_link import MODES
from .structured_continuation import check_split


def examples():
    practice = training(panels())
    if len(practice) != 2304 or any(q.ops == OMIT for q in practice):
        raise ValueError("Unexpected practice population")
    plan = batches(7612, "staged", 36864)
    return [(task, encode([practice[i] for i in indices], "cpu"))
            for task, indices in plan[24576:24579]]


def observe(item, mode, mini):
    """Measure the actual clipped gradient and signed AdamW step on one batch."""
    net, opt = initialized(7716, True, "cpu", mini)
    before = [p.detach().clone() for p in net.parameters()]
    grads = []

    def capture(optimizer, args, kwargs):
        grads.extend(p.grad.detach().clone() for p in net.parameters())

    with opt.register_step_pre_hook(capture):
        row = step(net, opt, item, mode)
    verify_step(net, opt, 1)
    if len(grads) != len(before) or not torch.isfinite(row).all():
        raise ValueError("Invalid update")
    delta = [p.detach()-old for p, old in zip(net.parameters(), before, strict=True)]
    return row, grads, delta


def compare(reference, candidate):
    """Cosine, relative L2 error and largest absolute component difference."""
    aa = bb = ab = dd = peak = 0.
    for a, b in zip(reference, candidate, strict=True):
        x, y = a.double().flatten(), b.double().flatten()
        diff = y-x
        aa += float(x @ x)
        bb += float(y @ y)
        ab += float(x @ y)
        dd += float(diff @ diff)
        peak = max(peak, float(diff.abs().max()))
    if not (aa > 0 and bb > 0 and math.isfinite(aa+bb+dd)):
        raise ValueError("Need two finite nonzero directions")
    return ab/math.sqrt(aa*bb), math.sqrt(dd/aa), peak


class TraceCredit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = examples()

    def test_unmodified_update_and_optimizer(self):
        for mode in ("local", "zero"):
            a, b = (initialized(7716, True, "cpu", True) for _ in range(2))
            for item in self.items:
                self.assertTrue(torch.equal(advance(*a, item), step(*b, item, mode)))
                self.assertEqual(identity(a[0]), identity(b[0]))
                self.assertTrue(full_match(a[1].state_dict(), b[1].state_dict()))

    def test_equal_losses_different_credit(self):
        x, grad, delta = observe(self.items[0], "linked", True)
        y, other, moved = observe(self.items[0], "detached", True)
        # Only the gradient norm, metric two, can differ before the update.
        self.assertTrue(torch.equal(torch.cat((x[:2], x[3:])), torch.cat((y[:2], y[3:]))))
        self.assertGreater(compare(grad, other)[1], 0)
        self.assertGreater(compare(delta, moved)[1], 0)

    def test_split_with_inherited_moments(self):
        for mode in MODES:
            with self.subTest(mode=mode):
                net, opt = initialized(7716, True, "cpu", True)
                advance(net, opt, self.items[0])
                expected = iter(((2, False), (3, False), (3, True)))

                def checked(n, o, b):
                    cursor, recompute = next(expected)
                    step(n, o, b, mode, recompute=recompute)
                    verify_step(n, o, cursor)

                result = check_split(net, opt, self.items[1:], "cpu", advance=checked)
                self.assertEqual(list(expected), [])
                self.assertFalse(opt.state)  # The destructive probe clears moments after comparison.
                self.assertEqual(identity(net), result["model"])
                self.assertFalse(net._forward_hooks)

    def test_mistakes_leave_normal_forward_intact(self):
        net, opt = initialized(7716, True, "cpu", True)
        task, batch = self.items[0]
        first = identity(net)
        for item, mode in ((("V", batch), "linked"), (self.items[0], "other"),
                           ((task, tuple(t[:1] for t in batch)), "shift")):
            with self.assertRaises(ValueError):
                step(net, opt, item, mode)
        # The location objective raises after a real transformed forward.
        bad = (*batch[:3], torch.full_like(batch[3], 24), batch[4])
        with self.assertRaises(IndexError):
            step(net, opt, (task, bad), "linked")
        self.assertFalse(net._forward_hooks)
        self.assertEqual(first, identity(net))
        self.assertFalse(opt.state)


def full():
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    item = examples()[0]
    for baseline, others in (("local", ("zero", "offset", "shift", "linked")),
                             ("linked", ("detached",))):
        a, g, d = observe(item, baseline, False)
        assert sum(x.numel() for x in g) == 30451712
        for mode in others:
            b, h, e = observe(item, mode, False)
            assert torch.equal(a[:1], b[:1]) and torch.equal(a[3:], b[3:])
            if mode == "detached":
                assert torch.equal(a[1:2], b[1:2])
            print(baseline, mode, a[:3].tolist(), b[:3].tolist(), compare(g, h), compare(d, e), flush=True)
            del b, h, e
            gc.collect()
        del a, g, d
        gc.collect()


if __name__ == "__main__":
    full()
