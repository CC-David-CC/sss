"""Verify the original prefix, all continued draws and exclusions on synthetic practice."""

from itertools import chain
import json
from pathlib import Path
from random import Random
import unittest

from sss.records import digest
from sss.suites.ascii_school.reader_interleaved import ENDS, PARENTS, anchored, plan, schedule
from sss.suites.ascii_school.reader_substeps import SEEDS, SIZES, batches
from tools.residual.reader_interleaved import verify


class Interleaved(unittest.TestCase):
    def test_all_archives_and_waves(self):
        root = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer"
        protocol = (root/"SUBSTEPS-INTERLEAVED-EXTENSION.md").read_text()
        jobs = schedule()
        self.assertEqual(jobs[:6], tuple((61440, s, a) for a in ("packet", "sequence") for s in SEEDS))
        self.assertEqual(jobs[6:], tuple((73728, s, a) for _, s, a in reversed(jobs[:6])))
        for (s, a), pin in PARENTS.items():
            f = root/"paired/substeps"/f"compare-{s}-{a}-interleaved-49152.json"
            parent = json.loads(f.read_bytes())
            self.assertEqual(protocol.count(pin), 1)
            self.assertEqual(parent["archive"]["sha256"], pin)
            self.assertTrue(anchored(s, a, 61440, pin, parent))
            self.assertFalse(anchored(s, a, 73728, pin, parent))
            self.assertFalse(anchored(s, a, 61440, "different", parent))
            self.assertEqual(parent["design"]["order"], digest(batches(s, "interleaved", 49152)))
            child = dict(design=dict(parent["design"], start=49152, parent=pin),
                         sha256="next", rows=[dict(step=61440)])
            self.assertTrue(anchored(s, a, 73728, "next", child))
            child["design"]["parent"] = "wrong"
            self.assertFalse(anchored(s, a, 73728, "next", child))
            with self.assertRaisesRegex(ValueError, "predecessor"):
                verify(dict(design=dict(parent["design"], schedule="direct", start=49152)), parent)

    def test_partial_epochs(self):
        for seed in SEEDS:
            full = plan(seed, 73728)
            self.assertEqual("".join(t for t, _ in full), "VFCC"*18432)
            self.assertEqual(full[:61440], plan(seed, 61440))
            self.assertEqual(full[:49152], batches(seed, "interleaved", 49152))
            for task, size in SIZES.items():
                obs = list(chain.from_iterable(ids for t, ids in full if t == task))
                rng = Random(seed)
                for j in range(0, len(obs), size):
                    self.assertEqual(obs[j:j+size], rng.sample(range(size), size))

    def test_earlier_and_unregistered_runs_unchanged(self):
        for end in ENDS:
            with self.assertRaises(ValueError):
                batches(7612, "interleaved", end)
        for seed, end in ((7611, 61440), (7612, 49152), (7613, 86016)):
            with self.assertRaises(ValueError):
                plan(seed, end)
