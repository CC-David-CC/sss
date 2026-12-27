"""Pilot boundaries. No accelerator, archived weights or training job used."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import torch

from sss.records import digest
from sss.suites.ascii_school.learned.sizes import WIDTHS, footprint
from ..dnpa_probe import identity
from ..reader_compose import Composer
from .size_pilot import PacketPilot, bundle, check_capacity, initialize, pilot_plan, prepare, scope


class Pilot(unittest.TestCase):
    def test_equivalent_constructor(self):
        torch.manual_seed(7612)
        model = Composer(True, 192, 384, 3, 8)
        original = identity(model)
        del model
        fresh, opt = initialize("3M", 7612, "cpu")
        self.assertEqual(identity(fresh), original)
        self.assertFalse(opt.state)
        self.assertTrue(all(w.requires_grad for w in fresh.parameters()))
        self.assertEqual(len(fresh.layers), 8)

    def test_shape_only_and_original_guard(self):
        with torch.device("meta"):
            for name, (d, f, h, total) in WIDTHS.items():
                pilot = PacketPilot(name)
                self.assertEqual(sum(p.numel() for p in pilot.parameters()), total)
                self.assertEqual(pilot.layers[0].heads, h)
                self.assertEqual(tuple(pilot.layers[0].up.weight.shape), (2*f, d))
            with self.assertRaisesRegex(ValueError, "Above reference"):
                Composer(True, 896, 3456, 14, 8)

    def test_practice_prefix(self):
        k, cfg, items = pilot_plan("3M", 7612, "a"*64, False)
        self.assertEqual(k["order"], digest(items))
        self.assertEqual(k["protocol"], digest(cfg))
        self.assertFalse(cfg["continuation_parent"])
        data, _ = prepare(cfg)
        for task in "VFC":
            name, (x, second, y, _, _) = bundle(data, items, "cpu", task, 0)
            self.assertEqual(name, task)
            self.assertEqual(x.shape, (8, 99))
            self.assertEqual(y.shape, (8, 2))
            self.assertTrue((y[:, 1] == 27).all())
            if task == "C":
                self.assertFalse(((x[:, 1] == 13) & (second == 12)).any())
            else:
                self.assertIsNone(second)

    def test_declared_fraction_and_current_free_memory_both_bind(self):
        grant = dict(fraction=.12, reserve_gpu=500_000_000)
        device = 8_000_000_000
        check_capacity("3M", grant, device, device)
        with self.assertRaisesRegex(ValueError, "No space"):
            check_capacity("100M", grant, device, device)
        with self.assertRaisesRegex(ValueError, "No space"):
            check_capacity("30M", grant, 900_000_000, device)
        with self.assertRaisesRegex(ValueError, "No space"):
            check_capacity("3M", {**grant, "fraction": float("nan")}, device, device)

    def test_pilot_is_not_an_implicit_allocation(self):
        with TemporaryDirectory() as work, patch("sss_integration.learned.size_pilot.check_grant") as guard:
            grant = dict(volume=work, code="a"*64, purpose="E6-cost", max_parameters=30482944,
                         profile="3M", staging=2*footprint("3M")["adam_payload_B"]+64000000,
                         pipeline_checked=True, pilot_only=True, max_pilot_s=1)
            scope(grant, "p", grant["code"], "3M", Path(work))
            guard.assert_called_once_with(grant, "p")
            for bad in (dict(profile="100M"), dict(max_parameters=100), dict(pilot_only=False),
                        dict(pipeline_checked=False), dict(staging=100), dict(purpose="train"),
                        dict(max_pilot_s=float("inf")), dict(max_pilot_s=True)):
                with self.assertRaises(ValueError):
                    scope({**grant, **bad}, "p", grant["code"], "3M", Path(work))


if __name__ == "__main__":
    unittest.main()
