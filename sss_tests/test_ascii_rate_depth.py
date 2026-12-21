import json
import unittest
from copy import deepcopy
from pathlib import Path

from sss.suites.ascii_school.rate_depth import DEVICE, RATES, summary


def fixture():
    # Existing score panels are used only to exercise the matcher. Change
    # the fresh predictions deterministically to create a known interaction.
    pilots = json.loads(
        (Path(__file__).parents[1] / "docs/residual/fixture-v1/p4.json").read_bytes()
    )
    rows = []
    for p in pilots:
        if p["depth"]["forward"] != 2:
            continue
        for label, rate in RATES.items():
            r = deepcopy(p)
            del r["transfer"]
            r["depth"].update(device=DEVICE, peak_lr=rate)
            for row in r["rounds"]:
                add = (
                    (4 if r["depth"]["backward"] == 1 else 1)
                    if label == "quarter"
                    else 0
                )
                row["fresh"] = add
                for score in row["skills"].values():
                    score["fresh"] = 0
                row["skills"]["ascii.equal"]["fresh"] = add
            rows.append(r)
    return rows


class TestDepthPairs(unittest.TestCase):
    def test_effect_and_missing(self):
        rows = fixture()
        self.assertEqual(
            summary(rows[::-1])["mean"],
            {"k1_change": 4, "k2_change": 1, "interaction": 3},
        )
        for corrupt in (rows[:-1], rows[:-1] + [rows[0]], rows[:-1] + [rows[-3]]):
            with self.assertRaises(ValueError):
                summary(corrupt)

    def test_conflicts(self):
        for field, bad in (
            ("tokens", 0),
            ("paired", "0" * 64),
            ("training_tps", float("nan")),
            ("peak", 0),
        ):
            rows = fixture()
            rows[1]["rounds"][0][field] = bad
            with self.subTest(field=field), self.assertRaises(ValueError):
                summary(rows)

    def test_published_matched_closures(self):
        path = Path(__file__).parents[1] / "docs/residual/fixture-v1/rate-study.json"
        runs = json.loads(path.read_bytes())
        result = summary(runs)
        self.assertAlmostEqual(result["mean"]["interaction"], 17 / 3)
        self.assertEqual([r["seed"] for r in result["by_seed"]], [4201, 4202, 4203])
        self.assertTrue(all(r["k1_change"] > 0 for r in result["by_seed"]))
        self.assertEqual(len({x["candidate"] for r in runs for x in r["rounds"]}), 36)
        for r in runs:
            self.assertEqual(r["rounds"][-1]["tokens"], 1025702)
