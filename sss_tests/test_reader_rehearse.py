"""Independently replay the teaching order and the two clocks."""

from collections import Counter
from pathlib import Path
from random import Random
import re
import unittest

from sss.suites.ascii_school.reader_rehearse import (
    ARMS, ASSISTED, JOINT, METRICS, OFFSETS, SEEDS, START, WITHDRAW, assigned, reminder, source,
)
from sss.suites.ascii_school.reader_substeps import panels
from tools.residual.reader_rehearse_fit import GRID

ROOT = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/substeps"


class Rehearsal(unittest.TestCase):
    def test_clocks(self):
        self.assertEqual(START, 49152)
        self.assertEqual(ASSISTED, (24576, 27648))
        self.assertEqual(len(set(OFFSETS)), 24)
        self.assertEqual(tuple(sorted(OFFSETS)), OFFSETS)
        self.assertTrue(set(GRID) <= set(OFFSETS))
        self.assertEqual(tuple(t-WITHDRAW for t in OFFSETS if t >= WITHDRAW),
                         (0, 1, 8, 16, 32, 128, 512, 1536, 3072))
        self.assertEqual((len(METRICS), len(JOINT)), (12, 2))
        for i in range(3):
            self.assertEqual({assigned(seed, i) for seed in SEEDS}, set(ARMS))
            self.assertEqual({assigned(SEEDS[i], j) for j in range(3)}, set(ARMS))

    def test_every_reminder(self):
        for arm in ARMS:
            used = [reminder(arm, t) for t in range(1, 27649)]
            self.assertEqual(used[:24576], [(i, arm != "sham") for i in range(3072)]*8)
            self.assertEqual(used[24576:], [(None, False)]*3072)
        for name, step in (("target", 0), ("swap", 27649), ("sham", True), ("unknown", 1)):
            with self.assertRaises(ValueError):
                reminder(name, step)

    def test_composition_stream(self):
        data = panels()
        for seed in SEEDS:
            pins, parent, old, cases, ids, fields = source(ROOT, seed, data)
            self.assertEqual(parent["rows"][-1]["step"], START)
            self.assertEqual(pins["switch"]["3072"], old["rows"][-1]["model"])
            self.assertEqual(set(map(int, pins["switch"])), set(range(3072, 24577, 3072)))
            self.assertEqual(pins["examples"]+pins["field_examples"], 417792)
            self.assertEqual(pins["tokens"]+pins["field_tokens"], 41779200)
            self.assertEqual(pins["repeats"], 8)
            self.assertEqual({q.table for q in cases}, {p[0] for p in data["practice"]})
            self.assertEqual(Counter(q.ops for q in cases), {(0, 0): 768, (0, 1): 768, (1, 1): 768})
            rng = Random(seed)
            for epoch in range(96):
                draws = ids[epoch*288:(epoch+1)*288]
                self.assertEqual([i for b in draws for i in b], rng.sample(range(2304), 2304))
            for a, b in zip(fields["target"], fields["swap"], strict=True):
                self.assertEqual(Counter(y for x, y in a), Counter(y for x, y in b))
                self.assertEqual([x[:-1] for x, y in a], [x[:-1] for x, y in b])
                self.assertTrue(all(x[-1] != z[-1] for (x, _), (z, _) in zip(a, b)))

    def test_protocol(self):
        doc = ROOT.parents[1]/"SUBSTEPS-REHEARSE.md"
        for link in re.findall(r"\]\(([^)]+)\)", doc.read_text()):
            f, _, section = link.partition("#")
            self.assertTrue((doc.parent/f).is_file(), f)
            if section:
                self.assertIn("## "+section.replace("-", " "), (doc.parent/f).read_text().lower())
