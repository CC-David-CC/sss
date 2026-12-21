"""Signed longitudinal report from public counts. No access to the training host."""

import csv
import json
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from sss.records import file_sha256
from sss.suites.ascii_school.long_scores import (
    DOCS,
    MAIN,
    NAMES,
    SEEDS,
    Evidence,
    measure,
)
from tools.residual.long_chart import build, cell_score

INPUTS = DOCS / "residual/long-inputs"


class LongScores(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z = Evidence(INPUTS)

    def test_missing_is_distinct_from_wrong_and_zero(self):
        data = {("arm", s, 1): {"fresh": 0} for s in SEEDS}

        def result(end=1):
            return measure(data, "arm", 1, end, 2, "fresh")

        self.assertEqual(result()["normalized"], -100)
        for x in data.values():
            x["fresh"] = 1
        self.assertEqual(result()["normalized"], 0)
        del data["arm", 4202, 1]
        r = result()
        self.assertEqual(
            (r["observed_n"], r["missing_n"], r["missing_seeds"], r["net"]),
            (4, 2, "4202", 0),
        )
        self.assertIsNone(r["normalized"])
        self.assertIsNone(result(2)["net"])
        data["arm", 4201, 1]["fresh"] = 3
        with self.assertRaises(ValueError):
            result()
        for value in (1 / 2025 * 100, -0.1, 99.87, -99.6):
            self.assertNotIn(cell_score(value), ("0", "+100", "-100"))

    def test_endpoint_and_skill_totals(self):
        for i, expected in [(128, (1027, 272)), (256, (1226, 306)), (512, (1446, 362))]:
            for k, n, v in zip(("frozen", "fresh"), (675, 168), expected, strict=True):
                r = measure(self.z.learn, MAIN, i, i, n, k)
                self.assertEqual((r["correct"], r["net"]), (v, 2 * v - 3 * n))
                self.assertAlmostEqual(r["normalized"], 100 * r["net"] / (3 * n))
        self.assertEqual(
            measure(self.z.skills, "lookup", 512, 512, 8, "fresh")["correct"], 3
        )
        self.assertEqual(
            measure(self.z.skills, "repeat", 512, 512, 8, "fresh")["correct"], 24
        )
        for m in NAMES:
            self.assertEqual(
                measure(self.z.learn, m, 128, 128, 675, "frozen")["seeds"], 3
            )
        for m, v in [("q1-sum4", 962), ("q2-sum4", 9)]:
            self.assertEqual(
                measure(self.z.learn, m, 256, 256, 675, "frozen")["correct"], v
            )

    def test_studies_remain_distinct(self):
        for source, arm, at, x in [
            (self.z.width, "q2", 256, 657),
            (self.z.loops, "full1", 512, 1443),
            (self.z.learn, MAIN, 512, 1446),
        ]:
            self.assertEqual(measure(source, arm, at, at, 675, "frozen")["correct"], x)
        self.assertEqual(
            measure(self.z.forks, "big-low", 272, 272, 168, "fresh")["seeds"], 2
        )
        self.assertEqual(
            measure(self.z.forks, "small-low", 272, 272, 168, "fresh")["status"],
            "missing",
        )
        for row in self.z.movement():
            self.assertEqual(
                sum(row[k] for k in ("gained", "lost", "retained", "unresolved")),
                675 * 3 * 32,
            )
            self.assertEqual(row["net"], row["gained"] - row["lost"])

    def test_broken_archive(self):
        sample = next(INPUTS.glob("q1-sum4-4201-*.json"))
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / sample.name
            doc = json.loads(sample.read_bytes())
            doc["observations"][127][2] += 1
            p.write_text(json.dumps(doc))
            with self.assertRaisesRegex(ValueError, "Invalid practice or transition"):
                Evidence(p.parent)

    def test_verified_prefix(self):
        doc = json.loads(next(INPUTS.glob("q1-sum4-4201-256.json")).read_bytes())
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "q1-sum4-4201-256.json").write_text(json.dumps(doc))
            doc["observations"] = doc["observations"][:128]
            doc["horizon"] = 128
            doc["proof"]["checkpoint"] = "1" * 64
            p = root / "q1-sum4-4201-128.json"
            p.write_text(json.dumps(doc))
            self.assertEqual(
                Evidence(root).learn["q1-sum4", 4201, 128],
                self.z.learn["q1-sum4", 4201, 128],
            )
            doc["observations"][-1][3] += 1
            p.write_text(json.dumps(doc))
            with self.assertRaisesRegex(ValueError, "Conflicting earlier round"):
                Evidence(root)

    def test_public_export(self):
        with tempfile.TemporaryDirectory() as d:
            report = Path(d) / "new"
            build(report)
            with self.assertRaises(ValueError):
                build(report)
            for file in ("methods", "learning", "skills", "precision"):
                svg = ET.parse(report / (file + ".svg"))
                self.assertIsNotNone(svg.find("{*}title"))
                self.assertNotIn(
                    "script", [node.tag.split("}")[-1] for node in svg.iter()]
                )
            with (report / "matrix.csv").open() as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(
                len({(r["study"], r["mode"], r["panel"], r["last"]) for r in rows}),
                len(rows),
            )
            for r in rows:
                self.assertEqual(
                    int(r["expected_n"]), int(r["observed_n"]) + int(r["missing_n"])
                )
                self.assertEqual(r["normalized"] == "", r["status"] != "complete")
                if r["status"] == "missing":
                    self.assertEqual(r["net"], "")
                    continue
                self.assertEqual(int(r["net"]), int(r["correct"]) - int(r["wrong"]))
                if r["status"] == "complete":
                    self.assertAlmostEqual(
                        float(r["normalized"]),
                        100 * int(r["net"]) / int(r["observed_n"]),
                    )
            manifest = json.loads((report / "manifest.json").read_bytes())
            for filename, sha in manifest["outputs"].items():
                self.assertEqual(file_sha256(report / filename), sha)
            saved = DOCS / "residual/signed-long-256/manifest.json"
            if saved.exists():
                self.assertEqual(
                    saved.read_bytes(), (report / "manifest.json").read_bytes()
                )
