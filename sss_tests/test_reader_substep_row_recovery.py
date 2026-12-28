"""Protect both row-order schedules and check the partial pass at 196,608."""

from hashlib import sha256
import json
from pathlib import Path
import unittest

from sss.suites.ascii_school import reader_substeps_row_order as old
from sss.suites.ascii_school.reader_substeps_longer import plan
from sss.suites.ascii_school.reader_substeps_row_recovery import PLAN, RECOVERY, manifest, require_anchor
from tools.residual.reader_substeps_row_check import check_presentation, schedule

ROOT = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer"


class Recovery(unittest.TestCase):
    def test_registration_and_pairs(self):
        self.assertEqual(sha256((ROOT/"SUBSTEPS-ROW-RECOVERY.md").read_bytes()).hexdigest(), PLAN)
        self.assertEqual(RECOVERY.ends, (208896, 221184, 233472, 245760))
        jobs = list(schedule(recovery=True))
        self.assertEqual(len(jobs), len(set(jobs)))
        self.assertEqual(jobs, [(s, a, t+49152) for s, a, t in schedule()])
        self.assertEqual(len(jobs), 24)
        for cursor in (196607, 196608.0, 245760):
            with self.assertRaises(ValueError):
                RECOVERY.epoch(cursor)
        with self.assertRaises(ValueError):
            old.epoch(196608)

    def test_every_batch_matches_original(self):
        for seed in old.SEEDS:
            stream = plan(seed, RECOVERY.ends[-1])
            for cursor in range(RECOVERY.begin, RECOVERY.ends[-1]):
                self.assertEqual(stream[cursor], ("C", RECOVERY.indices(seed, cursor)))
            del stream

    def test_no_new_epoch_at_restart(self):
        self.assertEqual([RECOVERY.layout("varying", t) for t in (196608, 196799, 196800, 245759)],
                         [597, 597, 598, 767])
        base, earlier = old._practice()
        current, frames = old._banks(RECOVERY.ends[-1])
        self.assertEqual(base, current)
        self.assertEqual(earlier, {i: frames[i] for i in earlier})
        self.assertEqual(len(frames), 342)
        for t in (196608, 196799, 196800, 208895, 208896, 221184, 233472, 245759):
            ids = RECOVERY.indices(7614, t)
            for arm in ("fixed", "varying"):
                batch = RECOVERY.present(7614, arm, t, ids)
                tag = 426 if arm == "fixed" else (t-24576)//288
                for i, q in zip(ids, batch, strict=True):
                    self.assertEqual(q.table, frames[tag][i//36])
                    self.assertEqual((q.key, q.ops, q.answer()), (base[i].key, base[i].ops, base[i].answer()))
                with self.assertRaises(ValueError):
                    RECOVERY.present(7614, arm, t, ids[::-1])

    def test_frozen_manifests_and_six_distinct_parents(self):
        seen = set()
        for seed in old.SEEDS:
            for arm in ("fixed", "varying"):
                for step in old.ENDS:
                    file = ROOT/"paired/substeps"/f"rows-{seed}-{arm}-{step}.json"
                    parent = json.loads(file.read_bytes())
                    self.assertEqual(parent["design"]["presentation"], manifest(seed, arm, step))
                require_anchor(seed, arm, 208896, parent)
                seen.add(parent["sha256"])
                with self.assertRaises(ValueError):
                    require_anchor(seed, arm, 208896, dict(parent, sha256="0"*64))
                with self.assertRaises(ValueError):
                    require_anchor(seed, arm, 208896, dict(parent, rows=[dict(model="0"*64)]))
                with self.assertRaises(ValueError):
                    require_anchor(seed, arm, 245760, parent)
                prior = parent["design"]
                for end in RECOVERY.ends:
                    info = manifest(seed, arm, end)
                    cfg = dict(seed=seed, start=end-old.STEP, presentation=info, tokens=info["positions"],
                               composition=info["practice"])
                    check_presentation(cfg, prior, arm)
                    if end == 208896:
                        self.assertEqual(prior["presentation"]["last"], info["first"])
                    self.assertEqual(info["protocol"], PLAN)
                    with self.assertRaises(ValueError):
                        check_presentation(dict(cfg, presentation=dict(info, protocol=old.PLAN)), prior, arm)
                    prior = cfg
        self.assertEqual(len(seen), 6)
