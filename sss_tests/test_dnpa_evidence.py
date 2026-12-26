"""Compare the public packet pilot claims with recreated inputs and aggregate curves."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from sss.records import digest
from sss.suites.ascii_school.dnpa_pairs import panels
from tools.residual import audit_dnpa, replay_dnpa_data as replay


class PublishedPacketTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups = panels()
        cls.data = replay.manifest(cls.groups)
        cls.settings = json.loads(replay.REPORT.read_text())["settings"]

    def test_published_inputs_and_order(self):
        replay.verify(self.data, self.settings)
        for field, value in (("panels", {}), ("order", "changed")):
            changed = [dict(self.settings[0], **{field: value}), *self.settings[1:]]
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "mismatch"):
                replay.verify(self.data, changed)
        for rows in (self.settings[:-1], self.settings + self.settings[:1]):
            with self.assertRaises(ValueError):
                replay.verify(self.data, rows)

    def test_practice_export(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "practice.jsonl"
            replay.export_practice(path, self.groups)
            with self.assertRaises(FileExistsError):
                replay.export_practice(path, self.groups)
            rows = [json.loads(line) for line in path.read_text().splitlines()]
        self.assertEqual([r["index"] for r in rows], list(range(1536)))
        inputs = [[r["facts"], r["start"], r["paths"]] for r in rows]
        self.assertEqual(digest(inputs), self.data["panels"]["practice"])
        for row, table in zip(rows, self.groups["practice"], strict=True):
            self.assertEqual(row["targets"], [table.answer(p) for p in table.paths])

    def test_published_results(self):
        runs = audit_dnpa.audit(audit_dnpa.ROOT)
        self.assertEqual(audit_dnpa.chart(runs), (audit_dnpa.ROOT / "learning.svg").read_text())
        expected = {
            "fixed-zero": [384, 384, 384], "fixed-bp": [384, 375, 367],
            "fixed-dni": [1, 3, 3], "fixed-conditioned": [1, 1, 1],
            "ste-bp": [2, 2, 2], "ste-conditioned": [1, 3, 1],
        }
        for arm, counts in expected.items():
            final = [runs[s, arm][-1]["heldout"] for s in audit_dnpa.SEEDS]
            self.assertEqual([h["correct"] for h in final], counts)
            if arm == "fixed-zero":
                for h in final:
                    self.assertEqual(h["all_correct"], 192)
                    self.assertEqual(h["controls"]["shuffled_query"], 0)
                    for name in ("key", "relation", "needed"):
                        self.assertEqual(h["edits"][name]["flips"], 192)
                    for name in ("order", "ids", "irrelevant", "alternative"):
                        self.assertEqual(h["edits"][name]["flips"], 0)
