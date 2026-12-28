"""Bind the five loss arms to the same original practice draws."""

from pathlib import Path
from random import Random
import unittest

from sss.suites.ascii_school.reader_compose import OMIT, Request, training
from sss.suites.ascii_school.reader_signal import (
    EXECUTION, OFFSETS, SIGNALS, UPDATE, coincidences, contrasts, source,
)
from sss.suites.ascii_school.reader_substeps import SEEDS, panels

ROOT = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/substeps"


class Signal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = panels()

    def test_original_draws(self):
        for seed in SEEDS:
            pins, parent, child, cases, batches = source(ROOT, seed, self.data)
            self.assertEqual(pins["parent"], child["design"]["parent"])
            self.assertEqual(parent["rows"][-1]["step"], 49152)
            self.assertEqual((pins["examples"], pins["tokens"]), (1024, 102400))
            self.assertEqual([j for ids in batches for j in ids], Random(seed).sample(range(2304), 2304)[:1024])
            self.assertEqual(len(batches), OFFSETS[-1])
            self.assertTrue(all(q.ops != OMIT for q in cases))
            self.assertEqual({q.table for q in cases}, {p[0] for p in self.data["practice"]})

    def test_preserve_coincident_targets(self):
        q = training(self.data)[0]
        result = coincidences([q]*8)
        self.assertEqual([result[k] for k in UPDATE[3:7]], [1]*4)
        with self.assertRaises(ValueError):
            coincidences([q]*7+[Request(q.table, q.key, OMIT)])
        with self.assertRaises(ValueError):
            coincidences([q]*7)

    def test_grid(self):
        self.assertEqual(EXECUTION[0], "both")
        self.assertCountEqual(EXECUTION, SIGNALS)
        rows = list(contrasts())
        self.assertEqual(len(rows), 700)
        self.assertEqual(len({tuple(r.values()) for r in rows}), 700)
        self.assertTrue(all(SIGNALS.index(r["before"]) < SIGNALS.index(r["after"]) for r in rows))
