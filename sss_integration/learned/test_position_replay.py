"""Independent manufactured memory and stopped calls for the position replay."""

from copy import deepcopy
from unittest import TestCase

import torch

from sss.suites.ascii_school.learned.curriculum import bank
from sss.suites.ascii_school.reader_compose import functions
from sss.suites.ascii_school.structured_teaching import PAYLOAD, STOP
from .controller import Census, execute, requests
from .evaluate import evaluate, require_equal
from .position_replay import Directed, describe, flags, matched, one, paired
from .test_position import positional


def toy():
    episodes = bank("practice", binary=True)[:2]
    tape = torch.full((len(episodes), 1, 2, 2, 2, 12, 2), -1, dtype=torch.long)
    for i, ((table, reorder),) in enumerate(episodes):
        for j, rows in enumerate((table, reorder)):
            for rel, fn in enumerate(functions(rows)):
                for start, dest in enumerate(fn):
                    tape[i, 0, j, 0, rel, start] = torch.tensor([dest, STOP])
                    tape[i, 0, j, 1, rel, start] = torch.tensor([PAYLOAD+dest, STOP])
    return episodes, Census(tape)


class Replay(TestCase):
    def test_matches_supplied_and_unedited(self):
        tasks, tape = toy()
        model = positional()
        target = evaluate(None, tape, tasks, "binary")
        baseline = evaluate(model, tape, tasks, "binary")
        guided = one(model, tape, tasks, "both")
        require_equal(one(model, tape, tasks, "native"), baseline)
        require_equal(guided, target)
        self.assertEqual(describe(guided, target)["differences"], 0)
        self.assertEqual(guided["scores"]["BA"]["strict"], 24)
        self.assertEqual(baseline["scores"]["BA"]["original"], 0)
        self.assertEqual(guided["cost"]["calls"], 2*6*4*24)
        self.assertEqual(matched(flags(baseline)["BA"]["original"],
                                 flags(guided)["BA"]["original"])["gained"], 24)

    def test_cyclic_shift_has_no_correct_paths(self):
        tasks, tape = toy()
        model = positional()
        a = one(model, tape, tasks, "both")
        b = one(model, tape, tasks, "both_shift")
        self.assertEqual(a["ids"], b["ids"])
        self.assertNotEqual(a["decisions"], b["decisions"])
        self.assertEqual(b["scores"]["all"]["original"], 0)
        self.assertEqual(b["scores"]["all"]["endpoint"], 0)
        for left, right in zip(a["events"], b["events"]):
            self.assertEqual(left[0], right[0])
            self.assertEqual((left[1][5]+1) % 12, right[1][5])
            self.assertNotEqual(left[1][6], right[1][6])

    def test_wrong_return_propagates(self):
        tasks, tape = toy()
        f = tape.tokens[:, :, :, 0, :, :, 0]
        f.copy_((f+1) % 12)
        bad = one(positional(), tape, tasks, "both")
        self.assertEqual(bad["scores"]["all"]["original"], 0)
        self.assertEqual(bad["scores"]["all"]["endpoint"], 0)
        for a, b in bad["events"]:
            self.assertEqual(a[6], b[5])

    def test_bad_stop_must_terminate(self):
        tasks, tape = toy()
        tape.tokens[:, :, :, 0, :, :, 1] = -1
        bad = one(positional(), tape, tasks, "both")
        self.assertEqual(bad["scores"]["all"]["original"], 0)
        self.assertEqual(tape.lookups, 6*4*24)
        self.assertTrue(all(len(v) == 1 and v[0][8:10] == [1, 0] for v in bad["events"]))

    def test_new_requests_reset_the_cursor(self):
        _, tape = toy()
        model = Directed(positional(), "both")
        req = requests([(0, 3, (1, 0), 0)])
        with torch.inference_mode():
            a = execute(model, req, tape, trace=True)
            b = execute(model, req, tape, trace=True)
        self.assertTrue(torch.equal(a[0], b[0]))
        self.assertEqual(a[1], 2)
        with self.assertRaises(ValueError):
            model.memory(torch.tensor([[0, 1, 0]]))
        with self.assertRaises(ValueError):
            model.train().memory(req.ops)

    def test_no_invalid_settings(self):
        tasks, tape = toy()
        for control in ("target", "oracle", "gold"):
            with self.assertRaises(ValueError):
                one(positional(), tape, tasks, control)
        with self.assertRaises(ValueError):
            Directed(positional().train(), "native")

    def test_counts_cannot_replace_identity(self):
        tasks, tape = toy()
        target = evaluate(None, tape, tasks, "binary")
        changed = deepcopy(target)
        changed["events"][0][0][1] ^= 1
        with self.assertRaises(ValueError):
            describe(changed, target)
        changed = deepcopy(target)
        changed["groups"][0] = changed["groups"][1]
        with self.assertRaises(ValueError):
            flags(changed)
        with self.assertRaises(ValueError):
            paired({1: True}, {2: True})

    def test_fixed_total_can_mask_turnover(self):
        result = paired({1: True, 2: False}, {1: False, 2: True})
        self.assertEqual(result, dict(kept=0, lost=1, gained=1, neither=0))
