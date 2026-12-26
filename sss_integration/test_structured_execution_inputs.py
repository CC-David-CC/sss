"""Compare loader inputs on CPU without training or accessing fresh assessments."""

import csv
import json
import unittest
from itertools import islice
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.structured_replication import fingerprint
from sss.suites.ascii_school.structured_schedule import BLOCK, BLOCKS, indices, stream
from sss.suites.ascii_school.structured_teaching import panels
from .dnpa_probe import identity
from .structured_calibration import order
from .structured_corruption import practice
from .structured_horizon import batches
from .structured_teaching import Learner, batch

ROOT = Path(__file__).resolve().parents[1]/"docs/residual/structured-teaching"


def references():
    older = map(json.loads, (ROOT/"full-tuning/runs.jsonl").read_bytes().splitlines())
    taught, = (r for r in older if r["branch"] == "continue")
    run = map(json.loads, (ROOT/"delayed/wave.jsonl").read_bytes().splitlines())
    repeat, = (r["design"] for r in run if r["design"]["cell"] == "packet_on"
               and r["design"]["mode"] == "repeat" and r["design"]["seed"] == 7311)
    return {7310: taught, 7311: repeat}


class ExecutionInputs(unittest.TestCase):
    def test_separate_development_curves(self):
        with (ROOT/"corruption/lookup.csv").open(newline="") as f:
            clean = [(int(r["step"]), int(r["groups"])) for r in csv.DictReader(f)
                     if (r["device"], r["training"], r["panel"], r["records"], r["test"]) ==
                     ("cuda", "clean", "development", "24", "clean")]
        rows = map(json.loads, (ROOT/"delayed/wave.jsonl").read_bytes().splitlines())
        ref = references()[7311]
        run, = (r for r in rows if r["design"] == ref)
        packed = [(r["step"], r["stages"][-1]["groups"]) for r in run["rows"]]
        steps = [0, 96, 384, 768, 1536, 3072, 6144, 9216, 12288]
        self.assertEqual(clean, list(zip(steps, [0, 0, 0, 0, 0, 0, 42, 48, 48], strict=True)))
        self.assertEqual(packed, list(zip(steps, [0, 0, 0, 0, 0, 21, 47, 46, 48], strict=True)))

    def test_initial_states(self):
        with torch.random.fork_rng(devices=[]):
            for seed, ref in references().items():
                torch.manual_seed(seed)
                model = Learner(True)
                self.assertEqual(sum(t.numel() for t in model.parameters()), 30451712)
                self.assertEqual(identity(model), ref["initial"])
                del model

    def test_both_practice_orders_for_all_three_loaders(self):
        groups = panels()
        bank = batch([g["original"] for g in groups["practice"]], "cpu")
        # In repeat mode the packed loader can only index the first epoch.
        packed = bytearray(b"".join(islice(stream(), BLOCK)))
        orders = set()
        for seed, ref in references().items():
            self.assertEqual(fingerprint(groups["validation"]), ref["validation"])
            ids = indices(seed, False)
            self.assertEqual(order(seed, False, BLOCKS), ids)
            self.assertEqual(digest(ids), ref["order"])
            orders.add(ref["order"])
            dense, key = practice(groups["practice"], seed, "clean", "cpu", BLOCKS)
            compact = batches(packed, ids, False, "cpu")
            self.assertEqual(key, ref["order"])
            self.assertEqual(len(dense), 12288)
            for i, (left, right) in enumerate(zip(dense, compact, strict=True)):
                index = torch.tensor(ids[8*i:8*i+8])
                for a, b, source in zip(left, right, bank, strict=True):
                    self.assertEqual(a.dtype, b.dtype)
                    self.assertEqual(a.dtype, source.dtype)
                    self.assertTrue(torch.equal(a, b), i)
                    self.assertTrue(torch.equal(a, source.index_select(0, index)), i)
            del dense, compact
        self.assertEqual(len(orders), 2)
