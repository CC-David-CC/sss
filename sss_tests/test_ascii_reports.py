import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from sss.records import digest
from sss.suites.ascii_school import fresh_report
from sss.suites.ascii_school.table_practice import practice
from sss.suites.ascii_school.table_report import matched_lessons, verify_probe


class TestLookupChecks(unittest.TestCase):
    def test_lesson_substitution(self):
        def arm(name):
            return [digest(x) for x in practice(65, name)] + [
                str(i) for i in range(1952)
            ]

        a, b = arm("reuse"), arm("independent")
        matched_lessons(a, b, 65)
        for changed in (
            b[:-1],
            b[:-1] + ["other"],
            b[1:2] + b[:1] + b[2:],
            b[:-1] + [b[-2]],
        ):
            with self.assertRaises(ValueError):
                matched_lessons(a, changed, 65)
        with self.assertRaises(ValueError):
            matched_lessons(a, b, 66)

    def test_probe_coverage_and_bounds(self):
        p = {
            "candidate": "reference",
            "round": 96,
            "scores": [
                {
                    "rows": size,
                    "width": width,
                    "tool": tool,
                    "position": pos,
                    "total": 48 // size,
                    "first": 2,
                    "exact": 1,
                    "value": 2,
                    "call": 0,
                    "wrong_row": 0,
                }
                for size in (1, 2, 6)
                for width in (1, 6)
                for tool in (True, False)
                for pos in range(size)
            ],
            "swaps": {
                k: {"tables": 48, "constant": 44, "all_six": 1, "first": 23}
                for k in ("true", "false")
            },
        }

        def check(probe):
            verify_probe(probe, "reference", 96)

        check(p)
        for override in (
            {"candidate": "other"},
            {"round": 97},
            {"scores": p["scores"][1:]},
            {"scores": p["scores"] * 2},
            {"swaps": {}},
        ):
            with self.assertRaises(ValueError):
                check(p | override)
        for bad in ({"constant": 48}, {"first": 66}, {"first": 5}, {"first": 1.5}):
            with self.assertRaises(ValueError):
                check(p | {"swaps": p["swaps"] | {"true": p["swaps"]["true"] | bad}})
        for bad in ({"exact": 3}, {"call": -1}, {"wrong_row": 7}, {"tool": 0}):
            with self.assertRaises(ValueError):
                check(p | {"scores": p["scores"][:-1] + [p["scores"][-1] | bad]})


class TestFreshChecks(unittest.TestCase):
    @patch.object(fresh_report, "study")
    def test_only_matched_arms(self, read):
        with TemporaryDirectory() as tmp:
            roots = {k: Path(tmp) / k for k in ("bf16", "q4-master", "q4-direct")}

            def create(name, code):
                path = roots[name] / "4201"
                path.mkdir(parents=True, exist_ok=True)
                meta = (
                    {}
                    if name == "bf16"
                    else {"from_start": {"mode": name, "packed_initial": code}}
                )
                (path / "baseline.json").write_text(json.dumps(meta))

            for k in roots:
                create(k, "initial")
            row = {"round": 1, "tokens": 42, "selection": "same", "fresh_panel": "same"}
            d = {"initial": ["same"], "observations": [[row]]}
            read.return_value = d
            self.assertEqual(set(fresh_report.verify_modes(roots, 32)), set(roots))
            for bad in (
                {"initial": ["different"]},
                {"observations": [[row | {"tokens": 43}]]},
            ):
                read.side_effect = [d, d | bad]
                with self.assertRaises(ValueError):
                    fresh_report.verify_modes(roots, 32)
            read.side_effect = None
            create("q4-direct", "different")
            with self.assertRaises(ValueError):
                fresh_report.verify_modes(roots, 32)
