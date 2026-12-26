import unittest

from tools.residual.structured_switch import PATHS, audit, check_loss, crossings


class Crossings(unittest.TestCase):
    def test_condition_holds_twice(self):
        rows = [{"step": i, "cross": {k: {"relative": {"location": {"lost": v}}} for k in PATHS}}
                for i, v in zip((768, 769, 772, 784, 832, 896), (0, 3, 2, 2, 5, 3))]
        for v in crossings(rows).values():
            self.assertEqual(v, {"first": 769, "sustained": 832})
        self.assertIsNone(crossings(rows[:5])["current"]["sustained"])
        with self.assertRaisesRegex(ValueError, "Missing run"):
            audit([])

    def test_helper_identity(self):
        check_loss([[1, 3, 5, 7]]*4)
        with self.assertRaisesRegex(ValueError, "helper"):
            check_loss([[1, 3, 5, 9]]*4)

    def test_original_switch(self):
        import json
        from pathlib import Path
        from sss.records import file_sha256

        path = Path(__file__).resolve().parents[1]/"docs/residual/structured-teaching/switch/switch.jsonl"
        self.assertEqual(file_sha256(path), "d06af906cddc557c140bfb09b16352580622c59c0c5a8895ebca65844c08bef5")
        study = audit(list(map(json.loads, path.read_bytes().splitlines())))
        self.assertEqual([s["milestones"]["current"]["sustained"] for s in study[:4]],
                         [None, 784, 832, None])
        self.assertEqual(study[-1]["rows"][-1]["fit"], 760)
        probe = study[1]["rows"][-1]["cross"]
        self.assertEqual(probe["old_features"]["strict_rows"][-1], 48)
        self.assertEqual(probe["old_readout"]["strict_rows"][-1], 0)
        probe["old_features"]["relative"]["location"]["lost"] = 1
        with self.assertRaisesRegex(ValueError, "turnover"):
            audit(study)
