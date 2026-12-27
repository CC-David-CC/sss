"""Check the sixth matched composition reading against the first twelve waves."""

import json
import unittest

from sss.records import file_sha256
from tools.residual import reader_substeps_switch_edits as edits, reader_substeps_switch_programs as programs
from tools.residual.reader_substeps_field_switch import FORKS, ROOT, SEEDS, exposure, report
from tools.residual.reader_substeps_switch_chart import TOTAL, chart, partition
from tools.residual.reader_substeps_switch_clock import history, summary


class SixthReading(unittest.TestCase):
    def test_sources_and_reproduction(self):
        pins = {
            "switch-24576-43008.jsonl": "debce4ae7cd3bb604a6c9bd13323dca7152a1e1706d3dc9b615996523e4f62da",
            "switch-49152-67584.jsonl": "80f88c5f5dfda820eaca1dba2454768cbec31f8bcde2a6c2d289a7bb9d0afdb9",
            "switch-clock-12.jsonl": "838c2c58399433cbb0c8c291d6f328367df521de0e6a1f6b12bd846711f396de",
            "switch-programs-18432.json": "e1c4ec6ebaad9342bea2370976a3eebd73eae4dbb08f56345968d64ea73a2e94",
            "switch-locations-18432.svg": "5ff7b413e1e49da16377ef41abed5fa00111dcf671e0e9b7f46a8e6fae846af9",
        }
        for file, pin in pins.items():
            self.assertEqual(file_sha256(ROOT/file), pin)
        groups = history(12)
        runs = {f: {s: [run for wave in groups for run in wave
                        if (run["design"]["fork"], run["design"]["seed"]) == (f, s)]
                    for s in SEEDS} for f in FORKS}
        clock = [json.loads(line) for line in (ROOT/"switch-clock-12.jsonl").read_bytes().splitlines()]
        record = json.loads((ROOT/"switch-programs-18432.json").read_bytes())
        body = (ROOT/"SWITCH-18432.md").read_text()
        self.assertIn(exposure(*(runs[f] for f in FORKS)), body)
        for tables in (summary(groups, clock), *(report(runs[f]) for f in FORKS),
                       programs.report(runs, record, 18432), edits.report(runs, 18432)):
            for section in tables.values():
                self.assertIn(section, body)
        data = {(seed, family, f): [partition(run["rows"][0]["scores"]["fresh"]["native"]["cells"][family], n)
                                    for run in runs[f][seed]]
                for f in FORKS for seed in SEEDS for family, n in TOTAL.items()}
        self.assertEqual((ROOT/"switch-locations-18432.svg").read_bytes(), chart(data, 18432).encode())
        for seed in SEEDS:
            for fork in FORKS:
                for family, n in TOTAL.items():
                    curve = data[seed, family, fork]
                    self.assertEqual(len(curve), 6)
                    self.assertTrue(all(sum(parts) == n for parts in curve))
