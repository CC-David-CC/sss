import json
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

    def test_sealed_rewrites(self):
        from sss.records import file_sha256
        from tools.residual.reader_binding import references
        from tools.residual.reader_crossing import check as prior
        from tools.residual.reader_exchange import ROOT
        from tools.residual.reader_refresh import check

        path = ROOT/"refresh1.json"
        self.assertEqual(file_sha256(path), "80a041abd9035e43e84017b394548d99c180623ea68c50c0137a01f6fce6b34a")
        crossing = json.loads((ROOT/"crossing1.json").read_bytes())
        refs = [(r, prior(r, origin)["eligible"]) for r, origin in zip(crossing, references(), strict=True)
                if origin["cell"].startswith("packet")]
        rows = json.loads(path.read_bytes())
        self.assertEqual(len(rows), 4)
        passed = {}
        for row, (ref, eligible) in zip(rows, refs, strict=True):
            flags = check(row, ref, eligible)
            passed[row["cell"], row["mode"]] = {k for k, v in flags.items() if v}
        self.assertEqual(passed, {
            ("packet_baseline", "single"): set(),
            ("packet_route", "single"): {"eligible", "learned", "oracle"},
            ("packet_on", "repeat"): {"eligible", "interference"},
            ("packet_on", "new"): set(),
        })
