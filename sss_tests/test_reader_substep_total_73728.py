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
            "switch-24576-70656.jsonl": "c0e4f7d023780988d23e28db210f66d6038a0164aa6690ad68c34c837f7df04d",
            "switch-24576-73728.jsonl": "93cc8118755dfb5f7a7695018915ad70c7b4a0f24d68623277500937c02596a9",
            "switch-clock-24.jsonl": "c003d05682b0dae34f44fa7e320f40a91de1e6b40e37cf6e7459a7221aa6769d",
            "switch-total-73728.svg": "cf2ee33eafaea2cca32f3369035c5e34b85e5825886d0d1d7dc13a30c8c7bb9b",
        }.items():
            self.assertEqual(file_sha256(ROOT/name), pin)
        body = (ROOT/"TOTAL-73728.md").read_text()
        groups = history(24)
        timeline = [json.loads(r) for r in (ROOT/"switch-clock-24.jsonl").read_text().splitlines()]
        self.assertEqual(timeline[:-2], [json.loads(r) for r in
                         (ROOT/"switch-clock-22.jsonl").read_text().splitlines()])
        for section, table in summary(groups, timeline).items():
            number = 2 if section == "cost" else 4
            for line in table.splitlines()[-number:]:
                self.assertIn(line, body)
        from tools.residual import reader_substeps_switch_pairs as pairs
        record = ROOT/"switch-pairs-total.json"
        self.assertEqual(file_sha256(record), "413fc0a110747a3da49a71db3a32a4018c6270e55746db3eb8546f0a7db1e09d")
        primary = json.loads(record.read_bytes())
        runs = {f: {s: [run for wave in groups for run in wave
                        if (run["design"]["fork"], run["design"]["seed"]) == (f, s)]
                    for s in SEEDS} for f in FORKS}
        for section in pairs.report(runs, primary, "total").values():
            self.assertIn(section, body)
        self.assertIn(pairs.sustained_rates(groups, timeline, primary, "total"), body)
        early = {seed: [r for wave in groups for r in wave
                        if (r["design"]["seed"], r["design"]["fork"]) == (seed, FORKS[0])]
                 for seed in SEEDS}
        for stop in (-1, None):
            for table in report({s: rows[:stop] for s, rows in early.items()}).values():
                self.assertIn(table, body)

    def test_plot_uses_total_updates(self):
        data = series(73728, total=True)
        image = chart(data, 73728, total=True)
        self.assertEqual(image.encode(), (ROOT/"switch-total-73728.svg").read_bytes())
        for fork in FORKS:
            self.assertIn(f"switch {fork}, 73728 total updates, {73728-fork} composition updates", image)
        with self.assertRaises(ValueError):
            series(73728)
        with self.assertRaises(ValueError):
            series(49152, total=True)
