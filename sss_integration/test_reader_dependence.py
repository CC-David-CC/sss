import unittest

import torch

from sss.suites.ascii_school.reader_commands import EXAMPLES, PRACTICE
from sss.suites.ascii_school.reader_dependence import (
    JOINT, OTHER, OWN, TASKS, edits, evidence, masks, targets,
)
from .reader_commands import features, fit as old_fit
from .reader_dependence import evaluate, fit, inputs


class Dependence(unittest.TestCase):
    def test_discovery(self):
        for task, keep in zip(TASKS, (OWN, OTHER, JOINT, JOINT), strict=True):
            counts, plan = masks(task)
            self.assertEqual(plan["discovered"], keep)
            self.assertEqual(counts, tuple(tuple(72*v for v in row) for row in keep))
            for scores in edits(task, targets(task, EXAMPLES)).values():
                self.assertEqual(sum(v["n"] for v in scores.values()), 288)
                self.assertEqual(sum(v["wrong_change"] for v in scores.values()), 0)
        self.assertEqual(targets("either", PRACTICE), targets("different", PRACTICE))
        self.assertNotEqual(targets("either", EXAMPLES), targets("different", EXAMPLES))
        with self.assertRaises(ValueError):
            evidence(targets("either", EXAMPLES))

    def test_hashes_and_intervention(self):
        x = inputs(PRACTICE, JOINT)
        self.assertTrue(torch.equal(inputs(PRACTICE, OWN), features(PRACTICE, "local")))
        y = torch.tensor(targets("own", PRACTICE)).flatten()
        history, _ = fit(34, x, y)
        r, _ = evaluate("own", history, JOINT, False, False)
        old = old_fit(34, "joint")["rows"]
        self.assertEqual([(v["model"], v["decisions"]) for v in r],
                         [(v["model"], v["decisions"]) for v in old])
        patch, _ = evaluate("own", history, OTHER, False, True)
        self.assertEqual(patch[0]["model"], r[-1]["model"])
        self.assertEqual(len(patch), 1)
