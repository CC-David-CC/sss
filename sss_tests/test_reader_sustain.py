"""Verify all three practice streams without a model or device."""

from collections import Counter
from pathlib import Path
from random import Random
import re
import unittest

from sss.suites.ascii_school.reader_prevention import rehearsal
from sss.suites.ascii_school.reader_substeps import panels
from sss.suites.ascii_school.reader_sustain import (
    ARMS, CYCLE, JOINT, METRICS, OFFSETS, SEEDS, WITHDRAW, assigned, field_batches, source,
)
from sss.suites.ascii_school.structured_teaching import ASK, PAYLOAD, STOP

ROOT = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/substeps"


class Sustain(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = panels()

    def test_clocks_and_rotation(self):
        self.assertEqual(OFFSETS[:8], (0, 8, 16, 128, 512, 1536, 2944, WITHDRAW))
        self.assertEqual(tuple(t-WITHDRAW for t in OFFSETS[7:]), (0, 1, 8, 16, 32, 128, 512, 1536, 3072))
        self.assertEqual(len(set(METRICS)), 12)
        self.assertEqual(JOINT, (("path", "BA"), ("strict", "BA_strict")))
        for i in range(3):
            self.assertEqual({assigned(seed, i) for seed in SEEDS}, set(ARMS))
            self.assertEqual({assigned(SEEDS[i], j) for j in range(3)}, set(ARMS))
            self.assertEqual(assigned(SEEDS[i], 0), ARMS[i])
        for args in ((7611, 0), (7612, -1), (7612, 3), (7613, False)):
            with self.assertRaises(ValueError):
                assigned(*args)

    def test_all_training_cases(self):
        practice = self.data["practice"]
        lookup = {sum(rows, ()): (i, view) for i, pair in enumerate(practice)
                  for view, rows in enumerate(pair)}
        self.assertEqual(len(lookup), 128)
        for seed in SEEDS:
            pins, _, _, cases, batches, banks = source(ROOT, seed, self.data)
            self.assertEqual(pins["tokens"]+pins["field_tokens"], 7372800)
            self.assertEqual(len(cases), 2304)
            self.assertEqual({q.ops for q in cases}, {(0, 0), (0, 1), (1, 1)})
            self.assertEqual({q.table for q in cases}, {pair[0] for pair in practice})
            rng = Random(seed)
            stream = [i for _ in range(22) for i in rng.sample(range(2304), 2304)]
            self.assertEqual([i for b in batches for i in b], stream[:49152])
            anchors = rehearsal(seed, practice)
            for name, bank in banks.items():
                self.assertEqual(bank[:16], anchors[name])
                self.assertEqual(bank[-16:], anchors[name])
            roles, seen = {}, Counter()
            for t, (target, swap) in enumerate(zip(banks["target"], banks["swap"], strict=True)):
                self.assertEqual(Counter(y for x, y in target), Counter(y for x, y in swap))
                self.assertEqual(len({x[2:-1] for x, _ in target}), 8)
                self.assertEqual(Counter(x[1] for x, _ in target), {12: 4, 13: 4})
                for (x, y), (z, w) in zip(target, swap, strict=True):
                    self.assertEqual(x[:-1], z[:-1])
                    self.assertEqual((x[-1], z[-1]), (30, ASK) if x[1] == 13 else (ASK, 30))
                    index, view = lookup[x[2:-1]]
                    self.assertEqual(roles.setdefault(index, x[1]), x[1])
                    value, = (row[3] for row in practice[index][view] if row[:2] == x[:2])
                    for prompt, result in ((x[-1], y), (z[-1], w)):
                        self.assertEqual(result, (value-PAYLOAD if prompt == 30 else value, STOP))
                    seen[index, view, x[0]] += 1
                if (t+1) % CYCLE == 0:
                    cycle = banks["target"][t+1-CYCLE:t+1]
                    self.assertEqual(len({(lookup[x[2:-1]][0], x[0]) for g in cycle for x, _ in g}), 768)
                    self.assertEqual(Counter(y[0] for g in cycle for _, y in g),
                                     {k+p: 32 for k in range(12) for p in (0, PAYLOAD)})
            self.assertEqual(Counter(roles.values()), {12: 32, 13: 32})
            self.assertEqual(seen, {(i, v, k): 16 for i in range(64) for v in (0, 1) for k in range(12)})

    def test_reject_unregistered_practice(self):
        for seed, name, split in ((7611, "target", "practice"), (7612, "sham", "practice"),
                                  (7612, "swap", "validation"), (7613, "target", "fresh")):
            with self.assertRaises(ValueError):
                next(field_batches(seed, self.data[split], name))

    def test_protocol_links(self):
        doc = ROOT.parents[1]/"SUBSTEPS-SUSTAIN.md"
        for link in re.findall(r"\]\(([^)]+)\)", doc.read_text()):
            self.assertTrue((doc.parent/link).is_file(), link)
