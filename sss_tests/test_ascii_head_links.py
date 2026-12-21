import json
import unittest
from copy import deepcopy
from pathlib import Path

from sss.suites.ascii_school.head_report import link_selectivity


class AttentionSnapshot(unittest.TestCase):
    def test_link_and_tamper(self):
        directory = Path(__file__).parents[1] / "docs/residual/fixture-v1"
        study = json.loads((directory / "attention.json").read_bytes())
        replay = json.loads((directory / "selectivity.json").read_bytes())
        self.assertTrue(link_selectivity(study, replay))
        for bad in (replay[1:], replay[:-1] + replay[:1]):
            with self.assertRaises(ValueError):
                link_selectivity(study, bad)
        bad = deepcopy(replay)
        bad[0]["passes"][0]["key"]["correct"][1] += 0.3
        with self.assertRaises(ValueError):
            link_selectivity(study, bad)
        bad = deepcopy(replay)
        bad[0]["candidate"] = "0" * 64
        with self.assertRaises(ValueError):
            link_selectivity(study, bad)

    def test_article_matches_all_observations(self):
        root = Path(__file__).parents[1] / "docs/residual"
        study = json.loads((root / "fixture-v1/attention.json").read_bytes())
        lines = (root / "ATTENTION.md").read_text().splitlines()
        for arm in study["arms"]:
            rows = [
                run["observations"]
                for run in study["runs"]
                if run["config"]["arm"] == arm
            ]
            self.assertEqual(len(rows), 3)
            history = [
                sum(r[i]["diagnostic"]["exact"] for r in rows) for i in range(3)
            ]
            first = sum(r[-1]["diagnostic"]["first"] for r in rows)
            kept = sum(r[-1]["retained_other"] for r in rows)
            base = sum(r[0]["retained_other"] for r in rows)
            frozen = sum(r[-1]["exact"] for r in rows)
            fresh = sum(r[-1]["fresh"] for r in rows)
            entries = [line for line in lines if line.startswith(f"| {arm} · ")]
            self.assertEqual(len(entries), 1)
            self.assertEqual(
                [v.strip() for v in entries[0].split("|")[2:-1]],
                [
                    " → ".join(map(str, history)),
                    str(first),
                    f"{kept:,} / {base:,}",
                    f"{frozen:,}",
                    str(fresh),
                ],
            )
