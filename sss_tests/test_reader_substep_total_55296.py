"""Rebuild the two latest equal-position readings from the archived aggregates."""

import json
import unittest

from sss.records import file_sha256
from tools.residual.reader_substeps_field_switch import FORKS, ROOT, SEEDS, report
from tools.residual.reader_substeps_switch_chart import chart, series
from tools.residual.reader_substeps_switch_clock import history, summary


class EqualTraining(unittest.TestCase):
    def test_endpoints_and_clock(self):
        for name, pin in {
            "switch-24576-52224.jsonl": "27d81924f4d965ab193df6a5e6128789618024f8c72136f526fd7861598213b7",
            "switch-24576-55296.jsonl": "c5414be68ac92704af383bdf9c244530b3d910266102f3d656fe13ea4f994297",
            "switch-clock-18.jsonl": "20830c8246a841331700a4114b0b957c65039d0eb8cc9b97f759cba1b75b3866",
            "switch-total-55296.svg": "357d7208b23ce8ecab19d27def1e133203fe55fb7abc9542417bcd2bd95ba82a",
        }.items():
            self.assertEqual(file_sha256(ROOT/name), pin)
        body = (ROOT/"TOTAL-55296.md").read_text()
        groups = history(18)
        timeline = [json.loads(r) for r in (ROOT/"switch-clock-18.jsonl").read_text().splitlines()]
        self.assertEqual(timeline[:-2], [json.loads(r) for r in
                         (ROOT/"switch-clock-16.jsonl").read_text().splitlines()])
        for section, table in summary(groups, timeline).items():
            number = 2 if section == "cost" else 4
            for line in table.splitlines()[-number:]:
                self.assertIn(line, body)
        early = {seed: [r for wave in groups for r in wave
                        if (r["design"]["seed"], r["design"]["fork"]) == (seed, FORKS[0])]
                 for seed in SEEDS}
        for stop in (-1, None):
            for table in report({s: rows[:stop] for s, rows in early.items()}).values():
                self.assertIn(table, body)

    def test_plot_uses_total_updates(self):
        data = series(55296, total=True)
        image = chart(data, 55296, total=True)
        self.assertEqual(image.encode(), (ROOT/"switch-total-55296.svg").read_bytes())
        for fork in FORKS:
            self.assertIn(f"switch {fork}, 55296 total updates, {55296-fork} composition updates", image)
        with self.assertRaises(ValueError):
            series(55296)
        with self.assertRaises(ValueError):
            series(49152, total=True)
