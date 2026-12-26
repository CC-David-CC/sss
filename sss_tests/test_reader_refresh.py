import unittest

from tools.residual.reader_refresh import PAIRS, effects, identical


class Refresh(unittest.TestCase):
    def test_interference_requires_both_controls(self):
        def measure(positive):
            groups = dict(predicted=46, cross=0, shift=0, header=0, old=0,
                          recipient=44, donor=3, third=0, pair=48, placebo=positive)
            scores = {k: dict(groups=v) for k, v in groups.items()}
            changes = {}
            for name in PAIRS:
                a, b = name.split("-")
                diff = groups[a]-groups[b]
                changes[name] = dict(delta=diff, retained=groups[b], gained=diff, lost=0, low=diff, high=diff)
            return scores, changes

        scores, changes = measure(44)
        self.assertTrue(all(effects(scores, changes, True).values()))
        self.assertFalse(any(effects(scores, changes, False).values()))
        self.assertFalse(effects(*measure(46), True)["interference"])
        changes["predicted-header"]["low"] = 0
        self.assertFalse(effects(scores, changes, True)["learned"])
        changes["pair-placebo"]["lost"] += 1
        with self.assertRaises(ValueError):
            effects(scores, changes, True)

    def test_replay_includes_pair_and_copy_counts(self):
        row = dict(answers=600, groups=28, stops=765, own=6, diagonal=7, sources_correct=760,
                   given_correct=596, edits=dict(order=dict(flips=4)), seconds=7)
        self.assertTrue(identical(row, dict(row, seconds=9)))
        self.assertFalse(identical(row, dict(row, own=4)))
        self.assertFalse(identical(row, dict(row, edits={})))
