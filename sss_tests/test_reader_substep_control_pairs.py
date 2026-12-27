import unittest

from tools.residual.reader_substeps_control_pairs import ARCHES, SEEDS, align


def fixture():
    def block(arch, seed):
        design = dict(seed=seed, arch=arch, schedule="direct", initial=seed, parameters=30451712,
                      order=seed, practice=1, panels=1, recompute=[1, 2, 3, 5], mini=False,
                      tokens=9830400, start=0, steps=[0, 12288], torch="same", device="cuda")
        return dict(design=design, rows=[dict(step=12288)])

    return {a: {s: [block(a, s)] for s in SEEDS} for a in ARCHES}


class MatchChecks(unittest.TestCase):
    def test_wrong_seed_schedule_or_budget(self):
        align(fixture(), "direct", 12288)
        for k in ("seed", "arch", "schedule", "initial", "order", "panels", "tokens", "steps"):
            with self.subTest(k=k), self.assertRaises(ValueError):
                runs = fixture()
                runs["sequence"][7613][0]["design"][k] = "other"
                align(runs, "direct", 12288)

    def test_missing_seed_and_partial_cohort(self):
        for schedule, end in (("direct", 24576), ("staged", 12288), ("interleaved", 12288)):
            with self.assertRaises(ValueError):
                align(fixture(), schedule, end)
        runs = fixture()
        del runs["packet"][7614]
        with self.assertRaisesRegex(ValueError, "Missing reader"):
            align(runs, "direct", 12288)


class DirectResults(unittest.TestCase):
    def test_all_six_arms_and_both_comparisons(self):
        from sss.records import file_sha256
        from tools.residual.reader_substeps_trajectories import ROOT
        from tools.residual.reader_substeps_control_pairs import report
        from tools.residual.reader_substeps_curricula import report as curricula

        pins = (
            "f9633483157e5f7aba2303c38057582a6da603c3160043eaa755fc802dac4e1e",
            "8ec62c3b407fb56774d68df50500cf02cdfe09b33ecbeaa85d2dde8dbf5d16e7",
            "40daa495936b3e7467f121ca9ec0aff48ef35d1cdd8c7e8513eef48c2fae5557",
        )
        for seed, pin in zip(SEEDS, pins, strict=True):
            self.assertEqual(file_sha256(ROOT/f"compare-{seed}-sequence-direct-12288.json"), pin)
        doc = (ROOT/"DIRECT-PAIR.md").read_text()
        for t in report("direct", 12288).values():
            self.assertEqual(doc.count(t), 1)
        for end, match in ((12288, "total"), (36864, "composition")):
            self.assertEqual(doc.count(curricula("sequence", "direct", end, match)["deltas"]), 1)
