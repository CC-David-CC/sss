import unittest

from tools.residual.t3_continuation import anchors, retained


class DelayedLearning(unittest.TestCase):
    def test_anchors_match_seed_and_treatment(self):
        runs = anchors()
        self.assertEqual(len(runs), 6)
        for seed in (5211, 5212, 5213):
            for field in ("initial", "seed"):
                self.assertEqual(runs[seed, 2][field], runs[seed, 3][field])
            self.assertEqual([r["paired"] for r in runs[seed, 2]["rounds"]],
                             [r["paired"] for r in runs[seed, 3]["rounds"]])

    def test_turnover_distinguishes_recovery(self):
        skills = {i: str(i % 2) for i in range(8)}
        result = retained([0, 1, 2, 3], [0, 1, 4, 5], [0, 2, 4, 6], skills)
        self.assertEqual({k: v["total"] for k, v in result.items()}, dict(
            new_kept=1, new_lost=1, persistent=1, recovered=1, late=1, lost_since_start=2))
        self.assertEqual(result["new_lost"]["skills"], {"0": 0, "1": 1})
        for invalid in ([2, 2], [14]):
            with self.assertRaises(ValueError):
                retained([], invalid, [], skills)

    def test_schedule_rejects_changed_permutation_and_prefix(self):
        from pathlib import Path
        from unittest.mock import patch
        from sss.records import digest
        from tools.residual.t3_continuation import observe

        control = dict(seed=5211, initial="init", depth={"backward": 2}, rounds=[])
        data = {Path("baseline.json"): dict(initial="init", depth_screen=control["depth"], passed=[])}
        for step in range(1, 18):
            folder = Path(f"r{step:06d}")
            items = list(range(step, step+2048))
            fresh = {f"{step}-{i}": ["x", False] for i in range(168)}
            familiar = {str(i): ["x", False] for i in range(168)}
            row = dict(round=step, tokens=step*70, exact=0, retained=0, gained=0, lost=0, fresh=0,
                       familiar=0, qualified=False)
            data[folder / "training.json"] = dict(steps=64, examples=2048, selection=digest(items),
                                                   candidate_sha256=str(step))
            data[folder / "assessment.json"] = dict(row=row, passed=[], fresh=fresh, familiar=familiar,
                                                     selection=items)
            control["rounds"].append(dict(row, candidate=str(step), paired=digest(
                ["init", digest(items), sorted(fresh), sorted(familiar), row["tokens"]])))
        shared = {}
        with patch("tools.residual.t3_continuation.read", side_effect=data.__getitem__):
            observe(Path("."), control, 17, shared, {})
            data[Path("r000017/assessment.json")]["selection"].reverse()
            data[Path("r000017/training.json")]["selection"] = digest(data[Path("r000017/assessment.json")]["selection"])
            with self.assertRaisesRegex(ValueError, "Different selection"):
                observe(Path("."), control, 17, shared, {})
            data[Path("r000016/training.json")]["candidate_sha256"] = "another"
            with self.assertRaisesRegex(ValueError, "Changed prefix"):
                observe(Path("."), control, 16, {}, {})
