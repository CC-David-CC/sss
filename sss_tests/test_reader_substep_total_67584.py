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
            "switch-24576-64512.jsonl": "276bc16b468da78c863215e89c0b347e986141b1eb34f07f9052759beaaa1970",
            "switch-24576-67584.jsonl": "38a56f35929718a9084869c3f6e27940fdf07888acbc042d09ad220228f273cf",
            "switch-clock-22.jsonl": "89f94aeda12375aeec8b360d0e4402a8a73f5b0ba03c1addd4c54cc5272976ac",
            "switch-total-67584.svg": "3131ec11c84dcdcab1ff59ed2bb965216b4ea4e7377c2c07d16a9604a7594b2e",
        }.items():
            self.assertEqual(file_sha256(ROOT/name), pin)
        body = (ROOT/"TOTAL-67584.md").read_text()
        groups = history(22)
        timeline = [json.loads(r) for r in (ROOT/"switch-clock-22.jsonl").read_text().splitlines()]
        self.assertEqual(timeline[:-2], [json.loads(r) for r in
                         (ROOT/"switch-clock-20.jsonl").read_text().splitlines()])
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
        data = series(67584, total=True)
        image = chart(data, 67584, total=True)
        self.assertEqual(image.encode(), (ROOT/"switch-total-67584.svg").read_bytes())
        for fork in FORKS:
            self.assertIn(f"switch {fork}, 67584 total updates, {67584-fork} composition updates", image)
        with self.assertRaises(ValueError):
            series(67584)
        with self.assertRaises(ValueError):
            series(49152, total=True)
