import unittest
from pathlib import Path

from sss.suites.ascii_school.residual_report import read
from sss.suites.ascii_school.scratch_windows import LOW, provenance, read_rows, review

ROOT = Path(__file__).resolve().parents[1] / "docs/benchmarks/q4-start256"


class ScratchScreens(unittest.TestCase):
    def test_pairing(self):
        p = read(ROOT / "proofs.json")
        self.assertEqual(len(provenance(p)), 9)
        for key in ("schedule", "initial", "packed_initial", "mode", "checkpoint"):
            q = read(ROOT / "proofs.json")
            q["runs"][0][key] = (
                q["runs"][1][key] if key != "mode" else q["runs"][3][key]
            )
            if key == "schedule":
                q["runs"][0][key] = "0" * 64
            with self.assertRaises(ValueError):
                provenance(q)
        with self.assertRaises(ValueError):
            provenance({"runs": p["runs"][:-1]})

    def test_milestones(self):
        results = review(ROOT)
        self.assertEqual(len(results), 4)
        for mode, history in results.items():
            self.assertEqual(len(history["rows"]), 24)
            self.assertEqual(
                [v["round"] for v in history["decisions"]], [32, 64, 128, 256]
            )
            self.assertTrue(all(len(v["skills"]) == 21 for v in history["rows"]))
            self.assertTrue(all(v["tokens"] == 87515360 for v in history["endpoints"]))
        a = results["q4-direct"]["endpoints"][0]
        self.assertEqual((a["stable16"], a["exact"], a["fresh"]), (108, 347, 86))

    def test_earlier_publication_is_a_prefix(self):
        for mode in ("bf16", "q4-master", "q4-direct", "q4-stream"):
            target = ROOT.parent / "uniform256" if mode == "bf16" else ROOT / mode
            for name in ("rounds.csv", "skills.csv"):
                self.assertEqual(
                    read_rows(ROOT.parent / "q4-start32" / mode / name),
                    [v for v in read_rows(target / name) if int(v["round"]) <= 32],
                )

    def test_low_precision(self):
        low = ROOT.parent / "low256"
        data = review(low, LOW)
        self.assertEqual(
            [r["stable16"] for r in data["q1-sum4"]["endpoints"]], [132, 139, 150]
        )
        self.assertEqual(
            [r["stable16"] for r in data["q2-sum4"]["endpoints"]], [0, 0, 0]
        )
        self.assertEqual(
            [r["stable16"] for r in data["q4-sum4"]["endpoints"]], [112, 127, 119]
        )
        prior = read_rows(ROOT.parent / "low16/rounds.csv")
        for mode in LOW:
            current = {
                (r["seed"], r["round"]): r for r in read_rows(low / mode / "rounds.csv")
            }
            subset = [r for r in prior if r["mode"] == mode and r["group"] == "scratch"]
            self.assertEqual(len(subset), 48)
            for row in subset:
                r = current[row["seed"], row["round"]]
                for key in (
                    "exact",
                    "fresh",
                    "lost",
                    "retained",
                    "gained",
                    "tokens",
                    "train_loss",
                    "validation_loss",
                ):
                    self.assertEqual(float(row[key]), float(r[key]))

    def test_width_check(self):
        report = read(ROOT.parent / "low256/proofs.json")
        a = report["runs"][0]
        b = next(
            x
            for x in report["runs"]
            if x["mode"] != a["mode"] and x["seed"] == a["seed"]
        )
        b["packed_initial"] = a["packed_initial"]
        with self.assertRaises(ValueError):
            provenance(report, LOW)
