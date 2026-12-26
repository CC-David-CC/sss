from itertools import product
import unittest

from sss.suites.ascii_school.reader_address import tables
from sss.suites.ascii_school.reader_compose import KEYS, OMIT, PROGRAMS, views
from tools.residual.reader_ba_instructions import EDITS, aligned, separate


class PairedEdits(unittest.TestCase):
    def test_reversals(self):
        self.assertEqual({s: aligned(v) for s, v in tables().items()}, {"practice": 768, "validation": 576})

    def test_direct_pairs(self):
        # Each unique request has a single prediction, including some right symbols with wrong stop.
        pair = tables()["validation"][0]
        groups = [views(pair, key, op) for op, key in product(PROGRAMS, KEYS)]
        for name in EDITS:
            for mask in range(16):
                def prediction(r):
                    symbol = r.answer() if mask & (1 << PROGRAMS.index(r.ops)) else r.key
                    return symbol, r.key % 4 != 0

                def score(g):
                    x, y = g["original"], g[name]
                    a, b = prediction(x), prediction(y)
                    return dict(both=int(a == (x.answer(), True) and b == (y.answer(), True)),
                                flips=int(a != b), state=abs(x.key-y.key), logits=abs(a[0]-b[0]),
                                before=a[0]*(x.answer()-y.answer()), after=b[0]*(x.answer()-y.answer()))

                def pooled(gs):
                    values = [score(g) for g in gs]
                    entry = {k: sum(v[k] for v in values) for k in values[0]}
                    for k in ("state", "logits", "before", "after"):
                        entry[k] /= len(gs)
                    hit = sum(prediction(g["original"]) == (g["original"].answer(), True) for g in gs)
                    return dict(exact=hit, common=dict(families=len(gs)), edits={name: entry})

                f, b = [pooled([g for g in groups if (g["original"].ops == OMIT) == cross])
                        for cross in (False, True)]
                estimates = separate(f, b, len(KEYS), name)
                for cross, result in enumerate(estimates):
                    gs = [g for g in groups if g["original"].ops < g[name].ops
                          and (OMIT in (g["original"].ops, g[name].ops)) == bool(cross)]
                    self.assertEqual(len(gs), len(KEYS))
                    expected = pooled(gs)["edits"][name]
                    for k in ("both", "flips"):
                        self.assertEqual(result[k], expected[k])
                    for k in ("state", "logits"):
                        self.assertAlmostEqual(result[k], expected[k])
                    if name != "alternative":
                        self.assertAlmostEqual(result["shift"], expected["before"]-expected["after"])
                f["edits"][name]["both"] += 1
                with self.assertRaisesRegex(ValueError, "Unpaired"):
                    separate(f, b, len(KEYS), name)

    def test_report(self):
        from tools.residual.reader_ba_diagnostic import ROOT, anchors
        from tools.residual.reader_ba_instructions import load, measurements
        from tools.residual.reader_ba_long import audit_block

        lines = (ROOT/"BA-INSTRUCTIONS.md").read_text().splitlines()
        root, _ = anchors()
        first = [r for suffix in ("6", "rotation4", "rotation6", "rotation8")
                 for r in load(ROOT/f"ba12288-{suffix}.jsonl")]
        later = load(ROOT/"ba24576-rotation2.jsonl")
        for parent, runs, start, expected in ((root, first, 2304, 5184), (first, later, 12288, 576)):
            audit_block(parent, runs, start)
            seen = 0
            for r in runs:
                seed = str(r["design"]["seed"])
                arch, signal = r["design"]["cell"].title().split("_")
                for row in r["rows"]:
                    samples = {(s, layer, e): (a, b) for s, layer, e, a, b in
                               measurements(row, {"practice": 768, "validation": 576})}
                    seen += len(samples)
                for split in ("practice", "validation"):
                    if start == 2304 and split == "practice":
                        continue
                    prefix = [seed, arch, signal] if start == 2304 else [seed+" "+signal, arch, split.title()]
                    counts = ["/".join(str(p["both"]) for p in samples[split, 8, e]) for e in EDITS]
                    self.assertIn("|"+"|".join(prefix+counts)+"|", lines)
                if start == 12288 and seed == "7613":
                    for layer in (2, 4, 6, 8):
                        counts = [f"{p['both']}/{p['flips']}|{p['shift']:.3f}"
                                  for p in samples["validation", layer, "second"]]
                        self.assertIn(f"|{arch}|{layer}|"+"|".join(counts)+"|", lines)
            self.assertEqual(seen, expected)
