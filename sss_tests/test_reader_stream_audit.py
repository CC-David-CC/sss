import unittest

from tools.residual.reader_stream import ARMS, PAIRS, decide, score


def effects(groups):
    a = groups["pair"]
    return {k: dict(delta=a-b, low=a-b, high=a-b, retained=min(a, b),
                    lost=max(0, b-a), gained=max(0, a-b)) for k, b in groups.items() if k != "pair"}


class RepeatedReads(unittest.TestCase):
    def test_direction_and_missing_controls(self):
        held = dict.fromkeys(ARMS, 35)
        held.update(pair=44, full=48, clean=48)
        diff = effects(held)
        self.assertEqual(decide(held, diff, True), dict(eligible=True, reuse=True, second=True, damage=False))
        self.assertFalse(any(decide(held, diff, False).values()))
        diff["offset"]["low"] = 0
        self.assertFalse(decide(held, diff, True)["second"])
        held["pair"] -= 1
        diff = effects(held)
        self.assertEqual(decide(held, diff, True), dict(eligible=True, reuse=False, second=False, damage=True))
        diff["clean"]["high"] = 0
        self.assertFalse(decide(held, diff, True)["damage"])
        del diff["erase"]
        with self.assertRaises(ValueError):
            decide(held, diff, True)

    def test_all_correct_and_impossible_history(self):
        edits = {k: dict(n=n, both=n, flips=0 if k in ("history", "order") else n)
                 for k, n in PAIRS.items()}
        row = dict(answers=6144, stops=6144, margin=1., most_common=600, distinct=12,
                   by_step=[384]*16, blocks=[48]*4, episode=48, disagreed=[0]*16, edits=edits,
                   transitions=[dict(retained=48, lost=0, gained=0) for _ in range(3)])
        self.assertEqual(score(row, row, 384), 48)
        for wrong in (dict(episode=47), dict(blocks=[48, 48, 47, 48]), dict(disagreed=[1]*16)):
            with self.assertRaises(ValueError):
                score(dict(row, **wrong), row, 384)
        row["edits"]["history"]["flips"] = 1
        with self.assertRaises(ValueError):
            score(row, row, 384)
