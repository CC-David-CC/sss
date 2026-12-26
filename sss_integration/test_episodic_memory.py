import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
import torch

from sss.suites.episodic_memory.algebra import MODES
from sss.suites.episodic_memory.lexicon import LABEL, WIDTH, PAD, packed
from sss.suites.episodic_memory.game import lessons
from sss.suites.episodic_memory.worlds import world
from .dnpa_regularization import full_match
from .episodic_memory import learn, run, setup
from .episodic_probe import Session, flags, interventions, panels, targets


class MemoryPolicy(unittest.TestCase):
    def test_messages_and_action_replay(self):
        for split in ("atomic", "composition", "schema", "combined"):
            w = world(split, 5)
            for trace in lessons(w):
                for mode in MODES:
                    row = packed(trace, mode)
                    s = Session(w, trace.task, mode)
                    try:
                        for k in row:
                            if k >= LABEL:
                                s.advance(k-LABEL)
                        self.assertTrue(s.done)
                        self.assertEqual(s.context, [k % LABEL for k in row])
                        self.assertEqual(s.grade(trace)["exact"], 1)
                    finally:
                        s.memory.__exit__(None, None, None)

    def test_no_future_observation(self):
        trio = interventions(panels(2)["atomic"])[:3]
        self.assertNotEqual(trio[0].answer, trio[1].answer)
        self.assertEqual(trio[0].answer, trio[2].answer)
        rows = [packed(r, "compact") for r in trio]
        batch = torch.tensor(rows)
        x, y = targets(batch)
        self.assertEqual(int((y >= 0).sum()), sum(t >= LABEL for r in rows for t in r))
        pos = int(torch.nonzero(x[0] != x[1])[0])
        self.assertLess(int(y[0, pos-1]), 0)
        for arch in ("packet", "sequence"):
            net, _ = setup(arch, 7701, "cpu", mini=True)
            out = net(x)
            self.assertTrue(torch.equal(out[0, :pos], out[1, :pos]))
            self.assertEqual(len(flags(net, rows, "cpu")), len(rows))

    def test_release_previous_step_before_forward(self):
        # Two batches with unequal lengths exercise reuse of the same optimizer.
        rows = [packed(t, "packet") for t in lessons(world("practice", 0))]
        got = []
        for arch in ("packet", "sequence"):
            net, opt = setup(arch, 7701, "cpu", mini=True)

            def check(model, args):
                got.append(all(p.grad is None for p in model.parameters()))

            with net.register_forward_pre_hook(check):
                for batch in (rows[:8], rows[8:]):
                    data = np.array([r+[PAD]*(WIDTH-len(r)) for r in batch])
                    learn(net, opt, data, "cpu")
                    self.assertTrue(any(p.grad is not None for p in net.parameters()))
            self.assertTrue(all(int(state["step"]) == 2 for state in opt.state.values()))
        self.assertEqual(got, [True]*4)

    def test_split_resume(self):
        class Fixture:
            receipts = [("example", "fixture")]

            def __init__(self, data, mode):
                self.data = [packed(t, mode) for t in lessons(world("practice", 1))]

            def batch(self, i, repeat):
                rows = self.data[8*(i % 2):8*(i % 2)+8]
                return np.array([r+[PAD]*(WIDTH-len(r)) for r in rows])

        with TemporaryDirectory() as tmp, patch(__package__+".episodic_memory.Stream", Fixture):
            for arch in ("packet", "sequence"):
                root = Path(tmp)/arch
                root.mkdir()

                def execute(name, stop, **kw):
                    return run(None, root/name, arch, "sql", 7701, "cpu", stop, mini=True, **kw)

                prior = execute("a", 2)
                parent = root/"a"/"endpoint.pt"
                execute("b", 4, parent=parent, checksum=prior["checkpoint"])
                execute("c", 4)
                left, right = (torch.load(root/name/"endpoint.pt", weights_only=True) for name in "bc")
                self.assertTrue(all(full_match(left[k], right[k]) for k in ("net", "opt", "cpu", "cursor")))
                self.assertEqual(left["run"]["rows"][-1]["scores"], right["run"]["rows"][-1]["scores"])
                with self.assertRaises(ValueError):
                    execute("bad", 4, parent=parent, checksum="0"*64)
