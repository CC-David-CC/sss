import copy
import math
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

import torch
from torch.utils.checkpoint import checkpoint

from sss.suites.ascii_school.residual import ARMS, layout, plan, validate_plan

from .ascii_q4 import Q4, pack, unpack
from .ascii_residual import Feedback, decode, encode, fingerprint, finish
from .ascii_school_cuda import identity, load_checkpoint, make_opt, save_checkpoint


def grid(steps, arm):
    w = c = torch.zeros(1)
    a = b = Fraction(0)
    for step in steps:
        x = (w + float(step)) + c
        w = (x * 8).round() / 8
        _, carry, lost = finish(x, w, arm)
        c = carry if carry is not None else torch.zeros_like(w)
        y = a + step + b
        a = Fraction(round(y * 8), 8)
        b = (y - a) if arm == "F" else Fraction(0)
        yield w.item(), c.item(), lost.item(), float(a), float(b)


def setup(arm, observer=1):
    torch.manual_seed(701)
    net = torch.nn.Sequential(torch.nn.Linear(32, 32), torch.nn.Linear(32, 4))
    opt = make_opt(net, 0.001)
    q = Feedback(net, 12, arm, observe=observer)
    q.convert()
    return net, opt, q


def update(net, opt, q, i):
    q.expand()
    opt.zero_grad(set_to_none=True)
    g = torch.Generator().manual_seed(i + 10)
    x = torch.randn((4, 32), generator=g)
    for t in x.chunk(2):
        checkpoint(net, t, use_reentrant=False).square().sum().backward()
    q.optimizer_step(net, opt)
    q.expand()
    return net(x).detach()


def state(net, opt, q):
    return {
        "dense": {k: v for k, v in net.state_dict().items() if k not in q.params},
        "optimizer": opt.state_dict(),
        "q": q.save(),
        "cursor": q.step_index,
        "rng": torch.get_rng_state(),
    }


class Codec(unittest.TestCase):
    def test_ties_and_cancellation(self):
        for arm in ("D", "F"):
            rows = list(grid([Fraction(1, 64)] * 8, arm))
            self.assertEqual(rows[-1][:2], (0.125 if arm == "F" else 0, 0))
            for w, c, l, a, b in grid(
                [Fraction(i, 64) for i in (4, -4, -4, 8, 4, -12, 12, 1, -1)], arm
            ):
                self.assertEqual((w, c), (a, b))

    def test_all_storage(self):
        for arm in ARMS:
            for n in (1, 31, 32, 33, 95, 127):
                for x in (torch.linspace(-1, 1, n), torch.zeros(n)):
                    st = encode(x, arm)
                    y = decode(st, arm, n, x.device)
                    info = layout(arm, n)
                    self.assertEqual(
                        sum(t.nbytes for t in (st or {}).values()),
                        info["scales"] + info["payload"],
                    )
                    if arm == "D":
                        self.assertIsNone(y)
                    else:
                        self.assertEqual(y.shape, x.shape)
                        self.assertTrue(torch.isfinite(y).all())
                        if x.abs().max() == 0:
                            self.assertEqual(float(y.abs().max()), 0)
                        if arm.startswith("P"):
                            self.assertLessEqual(
                                float((y - x).abs().max()),
                                0.501 / ((1 << (int(arm[1:]) - 1)) - 1),
                            )
            with self.assertRaises(ValueError):
                encode(torch.tensor([float("nan")]), arm)
        for bad in ("P1", "unknown"):
            with self.assertRaises(ValueError):
                encode(torch.ones(32), bad)
        with self.assertRaises(OverflowError):
            encode(torch.tensor([1e6]), "H")
        for arm, bad in [("P2", 255), ("P4", 0), ("P8", -128)]:
            st = encode(torch.zeros(33), arm)
            st["data"][0, 0] = bad
            with self.assertRaises(ValueError):
                decode(st, arm, 33, "cpu")
        st = encode(torch.ones(33), "P8")
        st["data"][-1, -1] = 1
        with self.assertRaises(ValueError):
            decode(st, "P8", 33, "cpu")
        for arm in ("P2", "P4", "P8"):
            k = (1 << (int(arm[1:]) - 1)) - 1
            x = torch.tensor(
                [float(k), -float(k), 0.5, -0.5, 1.5, -1.5]
                if k > 1
                else [1.0, -1.0, 0.5, -0.5]
            )
            self.assertTrue(
                torch.equal(decode(encode(x, arm), arm, x.numel(), x.device), x.round())
            )

    def test_scale_and_conservation(self):
        for arm in ARMS:
            w = torch.zeros(64)
            c = w.clone()
            current = w.double()
            for i in range(18):
                d = torch.linspace(-0.03, 0.03, 64) * (-1 if i % 3 else 1)
                d[0] = 5 if i == 3 else -3 if i == 9 else 0
                target = w + d + c
                new = unpack(pack(target))
                _, next_c, lost = finish(target, new, arm)
                next_c = next_c if next_c is not None else torch.zeros_like(w)
                roundoff = (
                    new.double()
                    + next_c.double()
                    + lost.double()
                    - w.double()
                    - c.double()
                    - d.double()
                )
                self.assertLess(roundoff.abs().max().item(), 1e-6)
                current += d.double() - lost.double() + roundoff
                torch.testing.assert_close(
                    new.double() + next_c.double(), current, rtol=0, atol=1e-12
                )
                w, c = new, next_c

    def test_budget(self):
        d = plan()
        validate_plan(d)
        self.assertEqual(d["resources"]["updates"], 18432)
        self.assertEqual(d["resources"]["presentations"], 589824)
        self.assertEqual(len(d["jobs"]), 18)
        d["protocol"]["lr"] /= 2
        with self.assertRaises(ValueError):
            validate_plan(d)


class Optimizer(unittest.TestCase):
    def test_direct_legacy(self):
        net, opt, q = setup("D")
        other = copy.deepcopy(net)
        legacy = Q4(other, "q4-direct", 12)
        legacy.codes = copy.deepcopy(q.codes)
        b = make_opt(other, 0.001)
        for i in range(5):
            pred = update(net, opt, q, i)
            legacy.expand()
            b.zero_grad(set_to_none=True)
            x = torch.randn((4, 32), generator=torch.Generator().manual_seed(i + 10))
            for t in x.chunk(2):
                other(t).square().sum().backward()
            torch.nn.utils.clip_grad_norm_(
                other.parameters(), 1.0, foreach=True, error_if_nonfinite=True
            )
            b.step()
            legacy.encode()
            legacy.expand()
            self.assertTrue(torch.equal(pred, other(x)))
            self.assertEqual(identity(net), identity(other))
            self.assertEqual(fingerprint(opt.state_dict()), fingerprint(b.state_dict()))
            self.assertEqual(fingerprint(q.codes), fingerprint(legacy.codes))
            self.assertIsNone(q.carry)

    def test_commits(self):
        net, opt, q = setup("F")
        other, opt2, direct = setup("D")
        for i in range(2):
            update(net, opt, q, i)
            update(other, opt2, direct, i)
        self.assertEqual(fingerprint(opt.state_dict()), fingerprint(opt2.state_dict()))
        self.assertTrue(all(t["clipped"] for t in q.events))
        self.assertEqual(len(q.events), 4)
        for e in q.events:
            g = e["group"]
            for j in range(32):
                self.assertAlmostEqual(
                    g["next"][j] + g["carry"][j],
                    g["w"][j]
                    + g["previous"][j]
                    + g["d"][j]
                    - g["lost"][j]
                    + g["roundoff"][j],
                    places=11,
                )
        before = fingerprint(state(net, opt, q))
        self.assertFalse(q.optimizer_step(net, opt, skip=True))
        self.assertEqual(before, fingerprint(state(net, opt, q)))
        net.eval()
        with torch.no_grad():
            net(torch.ones(1, 32))
        self.assertEqual(before, fingerprint(state(net, opt, q)))
        self.assertTrue(all(e["lost"] == 0 for e in q.events))

    def test_frozen_zero_and_decay(self):
        net, opt, q = setup("F")
        p = net[0].weight
        p.requires_grad_(False)
        before = fingerprint([q.codes["0.weight"], q.carry["0.weight"]])
        other = net[1].weight
        ref = other.detach().clone()
        other.grad = torch.zeros_like(other)
        q.optimizer_step(net, opt)
        self.assertEqual(
            before, fingerprint([q.codes["0.weight"], q.carry["0.weight"]])
        )
        q.expand()
        c = decode(q.carry["1.weight"][0], "F", other.numel(), other.device)
        torch.testing.assert_close(
            other.detach() + c.view_as(other),
            ref * (1 - 0.001 * 0.1),
            rtol=0,
            atol=1e-8,
        )

    def test_restart(self):
        for arm in ARMS:
            for split in (1, 3, 4):
                net, opt, q = setup(arm)
                for i in range(split):
                    update(net, opt, q, i)
                self.assertTrue(any(r["changed_scales"] for r in q.events))
                with tempfile.TemporaryDirectory() as tmp:
                    save_checkpoint(Path(tmp), "slot", state(net, opt, q), 0)
                    snap = load_checkpoint(Path(tmp) / "slot.pt")
                for i in range(split, 6):
                    expected = update(net, opt, q, i)
                old = fingerprint(state(net, opt, q))
                net, opt, q = setup(arm)
                torch.set_rng_state(snap["rng"])
                net.load_state_dict(snap["dense"], strict=False)
                opt.load_state_dict(snap["optimizer"])
                q.restore(snap["q"], step=snap["cursor"])
                for i in range(snap["cursor"], 6):
                    predicted = update(net, opt, q, i)
                self.assertTrue(torch.equal(expected, predicted))
                self.assertEqual(old, fingerprint(state(net, opt, q)))

    def test_invalid(self):
        net, opt, q = setup("P4")
        saved = q.save()
        with self.assertRaises(ValueError):
            q.restore(saved, step=1)
        with self.assertRaises(ValueError):
            setup("P2")[2].restore(saved, step=0)
        del saved["residual"]
        with self.assertRaises(ValueError):
            q.restore(saved, step=0)
        st = copy.deepcopy(q.save())
        st["residual"]["0.weight"][0]["data"][0, 0] = 0
        with self.assertRaises(ValueError):
            q.restore(st, step=0)
        net[0].weight.grad = torch.full_like(net[0].weight, math.nan)
        before = fingerprint(q.save())
        with self.assertRaises(RuntimeError):
            q.optimizer_step(net, opt)
        self.assertEqual(before, fingerprint(q.save()))


class IsolatedParent(unittest.TestCase):
    def test_snapshot(self):
        import shutil
        from unittest.mock import patch

        from sss.records import file_sha256

        from .ascii_residual_fixture import immutable_copy

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            src = path / "parent.pt"
            save_checkpoint(path, "parent", {"x": torch.tensor(2)}, 0)
            expected = file_sha256(src)
            dst = path / "fork.pt"
            with self.assertRaises(ValueError):
                immutable_copy(src, dst, expected)
            for p in path.iterdir():
                p.chmod(0o400)
            with self.assertRaises(ValueError):
                immutable_copy(src, dst, "0" * 64)
            self.assertEqual(int(immutable_copy(src, dst, expected)["x"]), 2)
            self.assertFalse(src.samefile(dst))
            real = shutil.copyfile

            def move(a, b):
                result = real(a, b)
                src.chmod(0o600)
                src.write_bytes(b"changed")
                return result

            with (
                patch("shutil.copyfile", side_effect=move),
                self.assertRaises(ValueError),
            ):
                immutable_copy(src, path / "race.pt", expected)
            self.assertFalse((path / "race.pt").exists())

    def test_assembled_resume(self):
        import json

        from .ascii_residual_fixture import panels, prepare, run_arm

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            bank = panels()
            sha = prepare(4201, bank, path / "source")
            for restart in (False, True):
                run_arm(
                    path / "source/parent.pt",
                    path / str(restart),
                    bank,
                    4201,
                    "P4",
                    sha,
                    "f" * 40,
                    restart=restart,
                )

            def get(restart, i):
                return json.loads(
                    (path / str(restart) / f"r{i:06d}/assessment.json").read_bytes()
                )

            for i in range(1, 5):
                a, b = get(False, i), get(True, i)
                for k in ("state", "scores", "coverage", "trace", "step"):
                    self.assertEqual(a[k], b[k])
