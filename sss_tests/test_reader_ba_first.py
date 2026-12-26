import unittest
from itertools import product

from tools.residual.reader_ba_first import aligned, bounds, measure, tables
from tools.residual.reader_ba_diagnostic import anchors


class FirstRead(unittest.TestCase):
    def test_bounds_enumerate_all_hit_patterns(self):
        for n in range(1, 5):
            seen = {}
            for b, a in product(product((0, 1), repeat=n), repeat=2):
                common = sum(x*y for x, y in zip(b, a, strict=True))
                for other in range(2*n+1):
                    key = sum(b)+other, sum(a)
                    values = seen.setdefault(key, [])
                    values.append((sum(b), common, sum(b)-common, sum(a)-common))
            for (familiar, ba), cases in seen.items():
                intervals = bounds(n, familiar, ba)
                for name, values in zip(("bb", "both", "bb_only", "ba_only"), zip(*cases), strict=True):
                    self.assertEqual(intervals[name], (min(values), max(values)))
        for bad in ((0, 0, 0), (12, 37, 1), (12, 30, 13), (12, -1, 10), (12, True, 3)):
            with self.assertRaises(ValueError):
                bounds(*bad)

    def test_pair_alignment(self):
        data = tables()
        self.assertEqual({k: aligned(v) for k, v in data.items()}, {"practice": 768, "validation": 576})
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            aligned(data["practice"][:1]*2)

    def test_reference_observations(self):
        runs, _ = anchors()
        for run in runs:
            for row in run["rows"]:
                for split, n in (("practice", 768), ("validation", 576)):
                    observations = list(measure(row, split, n))
                    self.assertEqual(len(observations), 8)
                    for item in observations:
                        self.assertLessEqual(item["bb_only"][0]+item["both"][0], n)
                        self.assertEqual(item["ba_only"][1]+item["both"][0], item["ba"])

    def test_paired_first_read_table(self):
        from tools.residual.reader_ba_diagnostic import ROOT, original
        from tools.residual.reader_ba_long import audit_block

        runs = original(["ba12288-6.jsonl", *(f"ba12288-rotation{k}.jsonl" for k in (4, 6, 8))],
                        "d0a56ab3aae9fbfc400a4fe686eefd8d6117c4cc01ebd8c183c7bf413744f66d")
        parent, _ = anchors()
        audit_block(parent, runs, 2304)
        report = (ROOT/"BA-FIRST.md").read_text().splitlines()
        for run in runs:
            design = run["design"]
            channel, teaching = design["cell"].title().split("_")
            samples = list(measure(run["rows"][-1], "validation", 576))
            fields = [str(design["seed"]), channel, teaching]
            for obs in samples[2:4]:
                self.assertEqual(obs["layer"], 4)
                low, high = obs["bb_only"]
                fields.extend([str(obs["ba"]), str(low) if low == high else f"{low}–{high}"])
            final = samples[-1]
            self.assertEqual(final["layer"], 8)
            fields.append(f"{final['answer_both']}/{final['answer_flips']}")
            self.assertIn("|"+"|".join(fields)+"|", report)
            if design["seed"] == 7613 and design["cell"] == "sequence_both":
                self.assertEqual(samples[3]["both"][0]-final["answer_both"], 572)
