"""Public checks for the A100 snapshot. These never access a model or a private run."""

import csv
import unittest
import xml.etree.ElementTree as ET
from collections import Counter

from .a100_chart import chart, series
from .a100_results import ROOT, check_scores, count_panel

REPORT = ROOT / "a100-20261222"


def read(name):
    with (REPORT / (name + ".csv")).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


class A100Snapshot(unittest.TestCase):
    def test_chart_replays_all_pairs(self):
        data = read("depth")
        output = chart(data)
        ET.fromstring(output)
        self.assertEqual(output, (REPORT / "learning.svg").read_text())
        stats = series(data)
        for d, frozen, fresh in [((1, 1), 86, 21), ((2, 2), 86, 19), ((2, 1), 0, 0)]:
            self.assertEqual(stats[d, 3][:2], (frozen, fresh))
        for bad in (data[:-1], data + [data[0]], data[:-1] + [data[0]]):
            with self.assertRaises(ValueError):
                series(bad)

    def test_individual_rounds(self):
        previous = {}
        panels = {}
        skills = read("skills")
        self.assertEqual(len(skills), 567)
        for r in read("depth"):
            keys = ("seed", "forward", "backward")
            key = tuple(r[k] for k in keys)
            step = r["round"]
            rows = [
                s
                for s in skills
                if s["round"] == step and all(s[k] == r[k] for k in keys)
            ]
            self.assertEqual(len({s["skill"] for s in rows}), 21)
            self.assertEqual(sum(int(s["frozen_items"]) for s in rows), 675)
            for col, metric in [
                ("frozen_hits", "frozen_675"),
                ("fresh_8", "fresh_168"),
                ("familiar_8", "familiar_168"),
            ]:
                self.assertEqual(sum(int(s[col]) for s in rows), int(r[metric]))
            hit = int(r["frozen_675"])
            self.assertEqual(2 * hit - 675, int(r["signed_frozen"]))
            self.assertEqual(int(r["retained"]) + int(r["gained"]), hit)
            self.assertEqual(int(r["retained"]) + int(r["lost"]), previous.get(key, 0))
            previous[key] = hit
            fingerprint = (
                r["selection_sha256"],
                r["fresh_panel_sha256"],
                r["familiar_panel_sha256"],
            )
            self.assertEqual(panels.setdefault(step, fingerprint), fingerprint)

    def test_malformed_scores_fail_closed(self):
        with self.assertRaises(ValueError):
            count_panel({"one": ["copy", False]}, "incomplete")
        with self.assertRaises(ValueError):
            count_panel({"one": ["copy", "false"]}, "wrong type")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            check_scores({"row": {"exact": 2}, "passed": ["x", "x"]}, set())
        with self.assertRaisesRegex(ValueError, "transitions"):
            check_scores(
                {
                    "row": {"exact": 1, "retained": 0, "gained": 1, "lost": 0},
                    "passed": ["x"],
                },
                {"x"},
            )

    def test_execution_is_distinct_from_acceptance(self):
        jobs = read("attempts")
        self.assertEqual(len({j["job"] for j in jobs}), 283)
        self.assertEqual(
            Counter(j["status"] for j in jobs), {"completed": 209, "failed": 74}
        )
        for j in jobs:
            self.assertEqual(
                len(j["result_sha256"]), 64 if j["status"] == "completed" else 0
            )
        coverage = read("coverage")
        self.assertEqual([int(r["id"]) for r in coverage], list(range(1, 116)))
        self.assertEqual(
            sum(r["catalog"] == "execution verified" for r in coverage), 59
        )
        for r in coverage:
            obs = [j for j in jobs if r["id"] in j["categories"].split()]
            if r["catalog"] == "outside snapshot":
                self.assertEqual(
                    (obs, r["failed"], r["cpu"], r["gpu"]), ([], "", "", "")
                )
                continue
            self.assertEqual(r["previous_evidence"], "Planned")
            counts = Counter(
                j["backend"] if j["status"] == "completed" else "failed" for j in obs
            )
            for field in ("cpu", "gpu", "failed"):
                self.assertEqual(counts[field], int(r[field]))
            self.assertGreater(counts["cpu"] + counts["gpu"], 0)

    def test_parent_overlap_and_budget(self):
        rows = read("optimizers")
        ckpts = read("checkpoints")
        self.assertEqual(len(rows), 12)
        for seed, n in zip(("4201", "4202", "4203"), (6, 12, 5), strict=True):
            parent = next(
                c["round3_sha256"]
                for c in ckpts
                if c["seed"] == seed and c["forward"] == "1"
            )
            a = [r for r in rows if r["seed"] == seed]
            self.assertEqual(len({r["arm"] for r in a}), 4)
            self.assertEqual({int(r["probe_seen_by_parent"]) for r in a}, {n})
            self.assertEqual({r["parent_sha256"] for r in a}, {parent})
            self.assertEqual(len({r["selection_sha256"] for r in a}), 1)
            self.assertEqual(len({r["before_nll"] for r in a}), 1)
            self.assertEqual(
                sorted(int(r["examples"]) for r in a), [2048, 2048, 2048, 4096]
            )

    def test_aggregate_probes_reference_checkpoint(self):
        parents = {
            r["seed"]: r["round3_sha256"]
            for r in read("checkpoints")
            if r["forward"] == "1"
        }
        jobs = {
            r["job"]: r["parent_sha256"] for r in read("attempts") if r["parent_sha256"]
        }
        self.assertEqual(len(jobs), 121)
        rows = read("probes")
        self.assertEqual(len(rows), 537)
        self.assertEqual(len({r["job"] for r in rows}), 87)
        for r in rows:
            self.assertEqual(jobs[r["job"]], parents[r["seed"]])
            self.assertTrue(0 <= int(r["hits"]) <= int(r["items"]))
