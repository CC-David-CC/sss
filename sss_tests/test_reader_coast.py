"""Check schedule, pairing and identity against the published answer-only draws."""

from hashlib import sha256
import json
from pathlib import Path
import re
import unittest

from sss.suites.ascii_school.reader_coast import ARMS, OFFSETS, PINS, contrasts, optimizer_step, source
from sss.suites.ascii_school.reader_substeps import SEEDS, panels


ROOT = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/substeps"


class Coast(unittest.TestCase):
    def test_answer_prefix(self):
        data = panels()
        self.assertCountEqual(PINS, SEEDS)
        for seed in SEEDS:
            pins, parent, child, cases, batches = source(ROOT, seed, data)
            raw = (ROOT/f"signal-{seed}.json").read_bytes()
            self.assertEqual(sha256(raw).hexdigest(), pins["signal"])
            prior = json.loads(raw)
            self.assertNotIn("restart", pins)
            self.assertEqual(parent["sha256"], child["design"]["parent"])
            for key in pins.keys()-{"plan", "signal"}:
                self.assertEqual(pins[key], prior[key])
            self.assertEqual((len(cases), len(batches), len(batches[0])), (2304, 128, 8))
        with self.assertRaises(ValueError):
            source(ROOT, 7615, data)

    def test_grid(self):
        self.assertEqual(ARMS, ("answer", "coast", "decay", "no_first", "reset", "frozen"))
        self.assertEqual(OFFSETS, (0, 1, 8, 32, 128))
        rows = list(contrasts())
        self.assertEqual(len(rows), 1050)
        self.assertEqual(len({tuple(r.values()) for r in rows}), 1050)
        self.assertTrue(all(ARMS.index(r["before"]) < ARMS.index(r["after"]) for r in rows))

    def test_optimizer_clock(self):
        for offset in OFFSETS:
            self.assertEqual([optimizer_step(name, offset) for name in ARMS],
                             [49152+offset]*4+[offset, 49152])
        for args in (("trace", 0), ("reset", -1), ("coast", True)):
            with self.assertRaises(ValueError):
                optimizer_step(*args)

    def test_links(self):
        path = ROOT.parents[1]/"SUBSTEPS-COAST.md"
        links = re.findall(r"\]\(([^)]+)\)", path.read_text())
        self.assertEqual(len(links), 7)
        for link in links:
            self.assertTrue((path.parent/link).is_file(), link)
