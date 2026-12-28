"""Keep the new horizons separate and bind each reader at the prior milestone."""

import json
import unittest

from sss.records import digest
from sss.suites.ascii_school.reader_substeps_lag import AT_BASE, BLOCKS as LAG, plan as earlier
from sss.suites.ascii_school.reader_substeps_longer import BASE, BLOCKS, STEP, lineage, plan
from sss.suites.ascii_school.reader_substeps_longer_pins import CHAINS, MODELS
from tools.residual.reader_substeps_fields import ROOT
from tools.residual.reader_substeps_longer_check import verify


def registered(seed, step=BASE):
    return json.loads((ROOT/f"lag-{seed}-{step}.json").read_bytes())


class LongerPlan(unittest.TestCase):
    def test_complete_histories(self):
        self.assertEqual(tuple(CHAINS), (7612, 7613, 7614))
        self.assertEqual(BLOCKS, tuple(range(159744, 245761, 12288)))
        for seed, chain in CHAINS.items():
            self.assertEqual(chain[0], AT_BASE[seed])
            self.assertEqual(len(set(chain)), 5)
            base = json.loads((ROOT/f"compare-{seed}-packet-staged-98304.json").read_bytes())
            self.assertEqual(MODELS[seed][0], base["rows"][-1]["model"])
            self.assertEqual(len(set(MODELS[seed])), 5)
            for i, step in enumerate(LAG, 1):
                record = registered(seed, step)
                self.assertEqual(record["rows"][-1]["model"], MODELS[seed][i])
                self.assertEqual(record["sha256"], chain[i])
                self.assertEqual(record["archive"]["sha256"], chain[i])
                self.assertEqual(record["design"]["lag_parents"], list(chain[:i]))

    def test_order_and_epochs(self):
        for seed in CHAINS:
            entire = plan(seed, BLOCKS[-1])
            self.assertEqual(entire[:BASE], earlier(seed, BASE))
            self.assertEqual(digest(entire[:BASE]), registered(seed)["design"]["order"])
            for step in BLOCKS[:-1]:
                self.assertEqual(plan(seed, step), entire[:step])
            for first in range(24576, len(entire)-287, 288):
                epoch = entire[first:first+288]
                self.assertTrue(all(task == "C" and len(batch) == 8 for task, batch in epoch))
                self.assertEqual(sorted(i for _, batch in epoch for i in batch), list(range(2304)))

    def test_immediate_and_older_parents(self):
        parent = registered(7612)
        wrong = dict(parent, rows=[dict(parent["rows"][-1], model="f"*64)])
        with self.assertRaisesRegex(ValueError, "Different model"):
            lineage(7612, BLOCKS[0], wrong, wrong["sha256"])
        chain = list(CHAINS[7612])
        for step in BLOCKS:
            self.assertEqual(lineage(7612, step, parent, parent["sha256"]), chain)
            for change in (dict(phase=1), dict(stream=7613), dict(start=0),
                           dict(lag_parents=["a"*64]+chain[1:-1])):
                bad = dict(parent, design=dict(parent["design"], **change))
                with self.assertRaises(ValueError):
                    lineage(7612, step, bad, parent["sha256"])
            cfg = dict(parent["design"], start=step-STEP, parent=chain[-1], lag_parents=chain[:])
            child = dict(sha256=digest(step), design=cfg, rows=[dict(step=step)])
            for bad in (dict(child, sha256=chain[0]), dict(child, design=dict(cfg, lag_parents=chain[1:]))):
                with self.assertRaisesRegex(ValueError, "Broken longer history"):
                    verify(bad, parent)
            parent = child
            chain.append(child["sha256"])

    def test_limits(self):
        for seed, end in ((7612, BASE), (7612, BLOCKS[-1]+STEP), (7612, 159744.0), (7611, BLOCKS[0])):
            with self.assertRaises(ValueError):
                plan(seed, end)
        with self.assertRaises(ValueError):
            earlier(7612, BLOCKS[0])
