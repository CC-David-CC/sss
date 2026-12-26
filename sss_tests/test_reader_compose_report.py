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

    def test_eight_pinned_runs(self):
        import json
        from pathlib import Path
        from sss.records import file_sha256
        from tools.residual.reader_compose import audit

        root = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired"
        path = root/"compose8.jsonl"
        self.assertEqual(file_sha256(path), "0019365805d80355a611c7e43ea79c15474d9d2480a8d3ed402fbeff7952f48b")
        rows = list(map(json.loads, path.read_bytes().splitlines()))
        self.assertEqual(rows[:2], list(map(json.loads, (root/"positives.jsonl").read_bytes().splitlines())))
        audit(rows)
        for run in rows[2:]:
            for panel in run["rows"][-1]["scores"].values():
                self.assertTrue(all(c["stages"][-1]["strict"] == 0 for c in panel["cells"].values()))
        novel = rows[4]["rows"][-1]["scores"]["validation"]["cells"]["omitted"]["stages"][-1]
        self.assertEqual(novel["helper"], [14, 0])
        self.assertEqual(novel["common"]["relevant"], dict(pairs=1728, flips=322, both=2))
        rows[4]["design"]["omitted"] = [0, 1]
        with self.assertRaisesRegex(ValueError, "Design mismatch"):
            audit(rows)
