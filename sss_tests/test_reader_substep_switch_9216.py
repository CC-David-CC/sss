"""Check the third matched composition reading against the first six waves."""

import json
import unittest

from sss.records import file_sha256
from tools.residual import reader_substeps_switch_edits as edits, reader_substeps_switch_programs as programs
from tools.residual.reader_substeps_field_switch import FORKS, ROOT, SEEDS, exposure, report
from tools.residual.reader_substeps_switch_chart import TOTAL, chart, partition
from tools.residual.reader_substeps_switch_clock import history, summary


class ThirdReading(unittest.TestCase):
    def test_sources_and_reproduction(self):
        pins = {
            "switch-24576-33792.jsonl": "11dcbe24fc47ed011f94ed13ae4e0ba3b8892f5b907421521aef387eeb975fe5",
            "switch-49152-58368.jsonl": "9e2393fb69f7bb24e6c242868252e372e28b2b9ce71e43bbbaebd670048e4d83",
            "switch-clock-6.jsonl": "822b4f37391c039efa2e6f3851586064e03c574b2855fc5105a70a10e3ead67e",
            "switch-programs-9216.json": "a838ef62548fdf009f266c83db56ddee0068025476e0da88d476a36a8366c763",
            "switch-locations-9216.svg": "9880d04a39fd9818c7cb66970ec5d968f8d6fd86b352a7acc293e95a5bccbfa7",
        }
        for file, pin in pins.items():
            self.assertEqual(file_sha256(ROOT/file), pin)
        groups = history(6)
        runs = {f: {s: [run for wave in groups for run in wave
                        if (run["design"]["fork"], run["design"]["seed"]) == (f, s)]
                    for s in SEEDS} for f in FORKS}
        clock = [json.loads(line) for line in (ROOT/"switch-clock-6.jsonl").read_bytes().splitlines()]
        record = json.loads((ROOT/"switch-programs-9216.json").read_bytes())
        body = (ROOT/"SWITCH-9216.md").read_text()
        self.assertIn(exposure(*(runs[f] for f in FORKS)), body)
        for tables in (summary(groups, clock), *(report(runs[f]) for f in FORKS),
                       programs.report(runs, record, 9216), edits.report(runs, 9216)):
            for section in tables.values():
                self.assertIn(section, body)
        data = {(seed, family, f): [partition(run["rows"][0]["scores"]["fresh"]["native"]["cells"][family], n)
                                    for run in runs[f][seed]]
                for f in FORKS for seed in SEEDS for family, n in TOTAL.items()}
        self.assertEqual((ROOT/"switch-locations-9216.svg").read_bytes(), chart(data, 9216).encode())
        self.assertEqual(data[7614, "familiar", 24576][-1], (1728, 0, 0, 0, 0))
        self.assertEqual(data[7614, "omitted", 24576][-1][:3], (0, 45, 0))
