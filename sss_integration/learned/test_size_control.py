"""Matched-size identity and dispatch tests without archived observations or a GPU."""

from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import torch

from sss.records import digest
from sss.suites.ascii_school.learned.ledger import key
from sss.suites.ascii_school.learned.segments import END, VERSION
from sss.suites.ascii_school.learned.sizes import bank_identity, geometry, orders
from tools.residual.learned.online import pin_config
from .replay import TOKENIZER
from .size_control import (census_key, field_source, online_record, policy_record,
                           screen_case)


class MatchedShape(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        seed, size = 7612, "3M"
        config = dict(profile=size, reader_seed=seed, pilot=False, version=VERSION,
                      bank=bank_identity(), geometry=geometry(size), code="a"*64)
        order = digest(orders(seed)["p4_fields"])
        part = dict(arm="p4_fields", task="F", seed=seed, start=END-3072, end=END,
                    order=order, protocol=digest(config))
        rec = key("E6-reader", digest(config), "b"*64, "p4_fields-49152",
                  geometry(size)["parameters"], seed, order, digest(config["bank"]))
        cls.meta = dict(config=config, segment=part, identity=rec, status="COMPLETE",
                        step=END, optimizer_step=END, run_id=digest(rec), checkpoint="c"*64,
                        model="d"*64, initial="e"*64, observations="f"*64,
                        code="a"*64, tokenizer=digest(TOKENIZER))
        cls.entry = field_source(cls.meta)

    def test_pre_switch_only(self):
        self.assertEqual(self.entry["parameters"], 2965248)
        self.assertEqual(census_key(self.entry, "a"*64)["parent"], "c"*64)
        for x in (dict(status="INTERRUPTED"), dict(step=36864),
                  dict(segment=dict(self.meta["segment"], arm="direct")),
                  dict(segment=dict(self.meta["segment"], arm="staged")),
                  dict(config=dict(self.meta["config"], pilot=True))):
            with self.assertRaisesRegex(ValueError, "field-practice"):
                field_source(dict(self.meta, **x))

    def test_distinguish_identical_callers_on_different_readers(self):
        tape = SimpleNamespace(tokens=torch.tensor([1]))
        panels = {"practice": (("fixture",), tape)}
        a, b = [policy_record(dict(self.entry, reader_run=digest(i)), "a"*64,
                              "balanced", "c"*64, "d"*64, panels, "e"*64)
                for i in (1, 2)]
        self.assertEqual(a["size"], 2965248)
        self.assertEqual(a["bank"], b["bank"])
        self.assertNotEqual(digest(a), digest(b))

    def test_existing_online_reducer_can_verify_the_new_ids(self):
        banks = {"2/validation": "f"*64, "8/fresh": "e"*64}
        for family, pin, split, length in (("supplied", None, "validation", 2),
                                           ("ordinary", "d"*64, "validation", 2),
                                           ("depth", "c"*64, "fresh", 8)):
            item, cfg = online_record(self.entry, "balanced", family, 12288, length, split, pin, banks)
            self.assertEqual(item, pin_config(cfg, self.entry, banks, dict(pin=pin) if pin else None))
            self.assertEqual(item["size"], 2965248)

    def test_reject_unauthorized_panels(self):
        for arm, mode, step, length, split, pin in (
                ("balanced", "depth", 9216, 4, "confirm", "d"*64),
                ("balanced", "learned", 9216, 2, "fresh", None),
                ("concentrated", "ordinary", 9216, 2, "fresh", "d"*64),
                ("balanced", "supplied", 12288, 2, "fresh", "d"*64)):
            with self.assertRaises(ValueError):
                online_record(self.entry, arm, mode, step, length, split, pin, {})

    def test_supplied_depth_is_not_an_ordinary_policy(self):
        args = SimpleNamespace(arm="balanced", length=8, step=12288, split="fresh",
                               bundle="depth-reference", policies=Path("absent"))
        record, measure = screen_case(args, self.entry, {}, "a"*64)
        outputs = {k: dict(cost=dict(calls=n)) for k, n in (("plain", 65), ("oracle", 74))}
        with patch("sss_integration.learned.size_control.planned", return_value=[]) as planned, \
             patch("sss_integration.learned.size_control.subpanel", return_value=outputs) as dispatch:
            actual = measure(None, lambda: None)
            planned.assert_called_once_with("fresh", length=8, binary=False)
            self.assertIsNone(dispatch.call_args.args[1])
            self.assertIsNone(dispatch.call_args.kwargs["discrete"])
        self.assertEqual(actual["calls"], 139)
        self.assertIsNone(actual["policy"])
        self.assertEqual(record["parent"], self.entry["checkpoint"])
