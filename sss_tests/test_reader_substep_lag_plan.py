import json
import unittest

from sss.records import digest
from sss.suites.ascii_school.reader_substeps_lag import AT_BASE, BASE, BLOCKS, STEP, lineage, plan
from sss.suites.ascii_school.reader_substeps_persistence import plan as original
from tools.residual.reader_substeps_compare import verify as previous
from tools.residual.reader_substeps_lag import BLOCKS as REGISTERED
from tools.residual.reader_substeps_lag_check import verify
from tools.residual.reader_substeps_trajectories import ROOT, SEEDS


def historical(seed):
    return json.loads((ROOT/f"compare-{seed}-packet-staged-{BASE}.json").read_bytes())


class LagPlan(unittest.TestCase):
    def test_original_anchors_epochs_and_prefixes(self):
        self.assertEqual(tuple(AT_BASE), SEEDS)
        self.assertEqual(BLOCKS, REGISTERED)
        for seed in SEEDS:
            record = historical(seed)
            self.assertEqual(record["sha256"], AT_BASE[seed])
            self.assertEqual(record["archive"]["sha256"], AT_BASE[seed])
            entire = plan(seed, BLOCKS[-1])
            self.assertEqual(entire[:BASE], original(seed, BASE))
            self.assertEqual(digest(entire[:BASE]), record["design"]["order"])
            for step in BLOCKS:
                self.assertEqual(plan(seed, step), entire[:step])
            for first in range(24576, len(entire)-287, 288):
                epoch = entire[first:first+288]
                self.assertTrue(all(task == "C" and len(batch) == 8 for task, batch in epoch))
                self.assertEqual(sorted(i for _, batch in epoch for i in batch), list(range(2304)))

    def test_chain_requires_original_and_immediate_parent(self):
        parent = historical(7612)
        pins = []
        for step in BLOCKS:
            pin = parent["sha256"]
            pins.append(pin)
            self.assertEqual(lineage(7612, step, parent, pin), pins)
            for wrong in (dict(parent, sha256="a"*64), historical(7614)):
                with self.assertRaises(ValueError):
                    lineage(7612, step, wrong, pin)
            cfg = dict(parent["design"], lag_parents=list(pins), start=step-STEP, parent=pin)
            parent = dict(sha256=digest(step), design=cfg, rows=[dict(step=step)])
        corrupt = dict(cfg, lag_parents=[AT_BASE[7613], *pins[1:]])
        with self.assertRaisesRegex(ValueError, "Broken lag history"):
            # A changed ancestry in the child cannot inherit the preceding archive.
            verify(dict(design=corrupt, sha256=digest(1)),
                   dict(design=dict(cfg, start=BLOCKS[-3], lag_parents=pins[:-1], parent=pins[-2]),
                        rows=[dict(step=BLOCKS[-2])], sha256=pins[-1]))

    def test_limits_remain_separate(self):
        for seed, end in ((7612, BASE), (7612, BLOCKS[-1]+STEP), (7615, BLOCKS[0]), (7612, 110592.0)):
            with self.assertRaises(ValueError):
                plan(seed, end)
        with self.assertRaises(ValueError):
            original(7612, BLOCKS[0])
        with self.assertRaisesRegex(ValueError, "Unregistered continuation"):
            previous(dict(design=dict(seed=7612, schedule="staged", start=BASE)),
                     historical(7612), extension=True)
