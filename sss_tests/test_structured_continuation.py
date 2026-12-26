from copy import deepcopy
import unittest

from tools.residual.audit_structured_delayed import milestones
from tools.residual.structured_continuation import PIN, STEPS, order, paired, parents, validate


class Resume(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prior = parents()[0]
        cls.shuffle = order()

    def test_order(self):
        self.assertEqual(self.shuffle, "edab6d0e3f79eeb916342e93768f1f5a14aa8635ebed384dd8299d40cd5e5948")
        self.assertEqual(STEPS[-2:], (141312, 147456))

    def test_group_intersection(self):
        a = dict(groups=[1, 0, 1, 0]*12)
        b = dict(groups=[1, 1, 0, 0]*12)
        self.assertEqual(paired(a, b), [1, 0, 0, 0]*12)
        for invalid in ([0]*47, [2]*48, [0.]*48):
            with self.assertRaises(ValueError):
                paired(a, dict(groups=invalid))

    def test_parent_and_timer_boundary(self):
        prior = self.prior
        last = prior["rows"][-1]
        rows = [dict(deepcopy(last), step=step, model=f"{step:064x}", elapsed=4.+i*2,
                     train_s=1.+i, exact_change=dict(retained=last["exact"], gained=0, lost=0))
                for i, step in enumerate(STEPS)]
        run = dict(branch="continue", seed=7310, torch=prior["torch"], parent=PIN, order=self.shuffle,
                   model=last["model"], checkpoint=prior["receipt"]["sha256"], schedule=list(STEPS),
                   train_tokens=39321600, split=dict(split=1, step=2, model="ab"*32),
                   restore_s=1., check_s=1., split_s=1., rows=rows, milestones=milestones(prior["rows"]+rows),
                   receipt=dict(prior["receipt"], model=rows[-1]["model"], cursor=147456, sha256="cd"*32))
        validate(run, prior, self.shuffle)
        for key, value in (("branch", "full_ft"), ("model", "ff"*32), ("restore_s", 4.),
                           ("checkpoint", "ff"*32), ("order", prior["order"])):
            with self.assertRaises(ValueError):
                validate(dict(run, **{key: value}), prior, self.shuffle)
        rows[0]["exact_change"]["lost"] += 1
        with self.assertRaises(ValueError):
            validate(run, prior, self.shuffle)

    def test_only_locked_extensions(self):
        from tools.residual.structured_continuation import next_steps

        for start in (98304, 147456, 196608):
            self.assertEqual(next_steps(start), tuple(start+6144*i for i in range(1, 9)))
        for start in (92160, 100000, 245760):
            with self.assertRaisesRegex(ValueError, "Unregistered"):
                next_steps(start)

    def test_chain_and_milestones_survive_another_restart(self):
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from sss.records import file_sha256
        from tools.residual.structured_continuation import chain, next_steps, parents

        def segment(old, pin):
            last = old["rows"][-1]
            steps = next_steps(last["step"])
            rows = [dict(deepcopy(last), step=step, model=f"{step:064x}", elapsed=5.+2*i,
                         train_s=1.+i, exact_change=dict(retained=last["exact"], gained=0, lost=0))
                    for i, step in enumerate(steps)]
            return dict(branch=old["branch"], seed=7310, torch=old["torch"], parent=pin, order=self.shuffle,
                        model=last["model"], checkpoint=old["receipt"]["sha256"], schedule=list(steps),
                        train_tokens=39321600, split=dict(split=1, step=2, model="ab"*32),
                        restore_s=1., check_s=1., split_s=1., rows=rows,
                        milestones=milestones(old["rows"]+rows),
                        receipt=dict(old["receipt"], model=rows[-1]["model"], cursor=steps[-1],
                                     sha256=f"{steps[-1]+1:064x}"))

        paired = dict(both=0, continue_only=0, full_ft_only=0, neither=48, continue_minus_full_ft=0)
        with TemporaryDirectory() as folder, patch("tools.residual.structured_continuation.order",
                                                   return_value=self.shuffle):
            anchor = parents()
            paths, pin = [], PIN
            for length in (36, 44, 52):
                item = Path(folder)/f"{length}.json"
                item.write_text(json.dumps(dict(runs=[segment(r, pin) for r in anchor], paired=paired)))
                paths.append(item)
                anchor, pin = chain(paths)
                self.assertEqual(pin, file_sha256(item))
                self.assertEqual(len(anchor[0]["rows"]), length)
                self.assertEqual(anchor[0]["milestones"]["first_fit"], 12288)
            with self.assertRaisesRegex(ValueError, "lineage"):
                chain(paths[1:])
