import unittest

from tools.residual.reader_compose import check_score, turnover


class CompositionEvidence(unittest.TestCase):
    def test_turnover(self):
        self.assertEqual(turnover([1, 1, 0, 0], [1, 0, 1, 0]), dict(retained=1, lost=1, gained=1))
        with self.assertRaises(ValueError):
            turnover([1], [0, 1])

    def test_correct_edits(self):
        relevant = ("key", "first", "second")
        nuisance = ("order", "alternative")
        s = dict(strict=12, exact=12, stop=12, edits={k: dict(flips=12 if k in relevant else 0, both=12)
                                                     for k in relevant+nuisance},
                 common=dict(families=12, complete=12, total=72, exact=72,
                             relevant=dict(pairs=36, flips=36, both=36), nuisance=dict(pairs=24, flips=0, both=24)))
        check_score(s, 12, False)
        s["edits"]["order"]["flips"] = s["common"]["nuisance"]["flips"] = 1
        with self.assertRaisesRegex(ValueError, "Impossible pair"):
            check_score(s, 12, False)

    def test_failed_controls(self):
        import json
        from pathlib import Path
        from sss.records import file_sha256
        from tools.residual.reader_compose import audit, CELLS

        path = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/positives.jsonl"
        self.assertEqual(file_sha256(path), "dcd58f08982c5195ede2d8dbafa3ae0bc5ac464463a19c7297082d7f52307cf6")
        runs = list(map(json.loads, path.read_bytes().splitlines()))
        audit(runs, CELLS[:2])
        for run, located in zip(runs, [1152, 48], strict=True):
            case = run["rows"][-1]["scores"]["validation"]["cells"]["familiar"]
            final = case["stages"][-1]
            self.assertEqual(final["helper"], [located, located])
            self.assertEqual(final["common"]["most_common"], 5760)
            self.assertEqual(final["strict"], 0)
        case["change"]["lost"] += 1
        with self.assertRaisesRegex(ValueError, "turnover"):
            audit(runs, CELLS[:2])
