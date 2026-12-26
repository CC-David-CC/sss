import unittest

import torch

from sss.suites.ascii_school.reader_cache import generate
from sss.suites.ascii_school.reader_crossing import family
from .reader_cache_run import ARMS, batch, compare, effects, evaluate
from .structured_teaching import Learner


class CacheScoring(unittest.TestCase):
    def test_directions_and_replay(self):
        torch.manual_seed(7693)
        net = Learner(True, 32, 64, 4, 8).eval()
        data = batch(list(family(generate(set())[0], 264000)), "cpu")
        stats = evaluate(net, *data[:3])
        self.assertEqual(stats["controls"]["scan"], 1)
        self.assertEqual(stats["cache_bytes"], 8*2*24*32*4)
        for row in stats["agreement"].values():
            self.assertEqual((row["changed"], row["outside"]), (0, 0))
        scores = stats["scores"]
        self.assertEqual(tuple(scores), ARMS)
        for a, b in (("free", "full"), ("stale", "sham")):
            for key in ("groups", "answers", "by_request", "edits"):
                self.assertEqual(scores[a][key], scores[b][key])
        self.assertAlmostEqual(stats["timing"]["pair"],
                               sum(stats["timing"][k] for k in ("locate", "write", "read")))

    def test_replay_failure_and_paired_direction(self):
        a = torch.zeros(8, 2)
        b = a.clone()
        b[0, 1] = 1
        self.assertEqual(compare((a, b), (b, a)), dict(changed=1, outside=1, maximum=1.0))
        flags = {arm: torch.zeros(48, dtype=torch.bool) for arm in ARMS}
        flags["pair"][:] = True
        flags["full"][:3] = True
        d = effects(flags)
        self.assertEqual(d["shift"], dict(delta=48, gained=48, lost=0, retained=0, low=48, high=48))
        self.assertEqual(d["full"]["retained"], 3)
