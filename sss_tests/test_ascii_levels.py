"""Synthetic fixtures only. No historical questions, answers or case IDs."""

from contextlib import redirect_stdout
from dataclasses import replace
import gzip
from io import StringIO
from itertools import islice
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from sss.__main__ import main
from sss.records import canonical, digest, file_sha256
from sss.suites.ascii_school import levels, school
from tools.residual.audit_levels import check_public


class History(unittest.TestCase):
    def test_structured_branch(self):
        branch = next(b for b in levels.catalog()["branches"] if b["id"] == "structured.v1")
        self.assertEqual((branch["parent"], branch["level"], branch["unit"], branch["size"]),
                         (levels.LEVEL0, 1, "held-out families per panel", 96))

    def test_quota_branch(self):
        branch = next(b for b in levels.catalog()["branches"] if b["id"] == "dnpa.v13")
        self.assertEqual((branch["parent"], branch["level"], branch["unit"], branch["size"]),
                         ("dnpa.v12", 2, "held-out graphs", 192))

    def test_exposure_branch(self):
        branch = next(b for b in levels.catalog()["branches"] if b["id"] == "dnpa.v12")
        self.assertEqual((branch["parent"], branch["level"], branch["unit"], branch["size"]),
                         ("dnpa.v11", 2, "held-out graphs", 192))

    def test_sharing_branch(self):
        branch = next(b for b in levels.catalog()["branches"] if b["id"] == "dnpa.v11")
        self.assertEqual((branch["parent"], branch["level"], branch["unit"], branch["size"]),
                         ("dnpa.v10", 2, "held-out graphs", 192))

    def test_interference_branch(self):
        branch = next(b for b in levels.catalog()["branches"] if b["id"] == "dnpa.v10")
        self.assertEqual((branch["parent"], branch["level"], branch["unit"], branch["size"]),
                         ("dnpa.v9", 2, "held-out graphs", 192))

    def test_compose_branch(self):
        branch = next(b for b in levels.catalog()["branches"] if b["id"] == "dnpa.v9")
        self.assertEqual((branch["parent"], branch["level"], branch["unit"], branch["size"]),
                         ("dnpa.v8", 2, "held-out graphs", 192))

    def test_recurrent_branch(self):
        branch = next(b for b in levels.catalog()["branches"] if b["id"] == "dnpa.v8")
        self.assertEqual((branch["parent"], branch["level"], branch["unit"], branch["size"]),
                         ("dnpa.v7", 2, "held-out graphs", 192))

    def test_forecast_branch(self):
        forecast = next(b for b in levels.catalog()["branches"] if b["id"] == "dnpa.v7")
        self.assertEqual((forecast["parent"], forecast["level"], forecast["unit"], forecast["size"]),
                         ("dnpa.v6", 2, "held-out graphs", 192))

    def test_public_snapshots(self):
        summary = check_public()
        self.assertEqual(summary["seed_rounds"], 9216)
        self.assertEqual(summary["skill_rows"], 193536)
        self.assertEqual(summary["cases"], 675)

    def test_branch_does_not_move_baseline(self):
        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(main(["levels"]), 0)
        data = json.loads(output.getvalue())
        base = data["baseline"]
        self.assertEqual(base["id"], "ascii-school.level0.v1")
        self.assertEqual(len(base["by_skill"]), 21)
        self.assertEqual(base["by_skill"]["needle"], 35)
        self.assertEqual(sum(base["by_skill"].values()), 675)
        future = replace(levels.BRANCHES[-1], id="test.v1", parent="dnpa.v6", level=2, size=42)
        with patch.object(levels, "BRANCHES", levels.BRANCHES + (future,)):
            self.assertEqual(levels.catalog()["baseline"], base)
        for invalid in (replace(future, id=levels.LEVEL0), replace(future, parent="unknown"),
                        replace(future, size=0), replace(future, level=0), replace(future, level=1)):
            with patch.object(levels, "BRANCHES", levels.BRANCHES + (invalid,)):
                with self.assertRaises(ValueError):
                    levels.catalog()

    def test_protocol_change_is_detected(self):
        with patch.dict(school.CHECKER, version=99):
            with self.assertRaisesRegex(ValueError, "protocol"):
                levels.catalog()

    def test_updated_manifest_cannot_replace_panel(self):
        # Exercise the real renderer on two disposable rows. No other split exists.
        rows = [r for _, r in islice(school.stream("test", (8, 8, 8)), 2)]
        info = levels.catalog()
        info["baseline"]["by_skill"] = {"primer": 2}
        with TemporaryDirectory() as temp, patch.object(levels, "catalog", return_value=info):
            root = Path(temp)
            data = root / "validation.jsonl.gz"

            def write(items):
                data.write_bytes(gzip.compress(b"".join(canonical(x) + b"\n" for x in items)))
                manifest = dict(name=school.NAME, version=school.VERSION, counts={"validation": {"primer": 2}},
                                sha256={"validation": file_sha256(data)})
                (root / "manifest.json").write_bytes(canonical(manifest))

            write(rows)
            with self.assertRaisesRegex(ValueError, "Different Level 0"):
                levels.validation(root)
            panel = []
            for r in rows:
                ids, mask = school.verify(r)
                panel.append([r["skill"], r["id"], digest(r), digest([list(ids), list(mask)]), sum(mask)])
            with patch.object(levels, "PANEL", digest(panel)):
                self.assertEqual(len(levels.validation(root)), 2)
                for altered in (rows[::-1], [rows[0], rows[0]], [dict(rows[0], hops=9), rows[1]]):
                    write(altered)
                    with self.assertRaises(ValueError):
                        levels.validation(root)

    def test_turnover_and_incomplete_evidence(self):
        cases = {"row-a": ("lookup", 2), "row-b": ("needle", 2)}

        def receipt(model, correct):
            return dict(split="validation", candidate_sha256=model * 64, records=[
                dict(id=k, passed=k == correct, hits=2 if k == correct else 1, labels=2)
                for k in cases
            ])

        old = receipt("a", "row-a")
        current = receipt("b", "row-b")
        report = levels.compare(cases, current, old)
        self.assertEqual([report[k] for k in ("correct", "previous_correct", "gained", "lost", "retained")],
                         [1, 1, 1, 1, 0])
        self.assertNotIn("row-a", json.dumps(report))
        a, b = current["records"]
        for records in ([a], [a, a], [a, dict(b, id="new")], [a, dict(b, passed=False)],
                        [a, dict(b, labels=3)], [a, dict(b, hits=True)]):
            with self.assertRaises(ValueError):
                levels.compare(cases, dict(current, records=records), old)
        with self.assertRaises(ValueError):
            levels.compare(cases, current, dict(old, split="blind"))
