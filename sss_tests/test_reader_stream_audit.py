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

    def test_four_frozen_histories(self):
        import json
        from pathlib import Path

        from sss.records import file_sha256
        from tools.residual.reader_stream import check, references

        path = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/history1.json"
        self.assertEqual(file_sha256(path), "0125943af51f237d5b5f93fb5bd3e69a7cead9321efb4d831b0f5634f1944b15")
        rows = json.loads(path.read_bytes())
        refs = [r for r in references() if r["cell"].startswith("packet")]
        results = [check(r, ref) for r, ref in zip(rows, refs, strict=True)]
        self.assertEqual([r["eligible"] for r in results], [False, True, True, False])
        for k in ("reuse", "second"):
            self.assertEqual([r[k] for r in results], [False, False, True, False])
        self.assertFalse(any(r["damage"] for r in results))
        _, route, repeat, new = rows
        clean = route["effects"]["clean"]
        self.assertEqual((clean["delta"], clean["low"], clean["high"]), (16, 10, 23))
        self.assertEqual(sum(repeat["scores"]["pair"]["disagreed"]), 0)
        self.assertEqual(repeat["scores"]["pair"]["answers"], 6144)
        self.assertEqual(repeat["drift"]["pair"][3::4], [768, 1536, 2304, 3072])
        self.assertEqual(sum(new["locations"]["both"]), 6144)
        self.assertEqual(new["scores"]["pair"]["edits"]["adjacent"]["flips"], 0)
