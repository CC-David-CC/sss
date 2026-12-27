"""Check the fifth matched composition reading against the first ten waves."""

import json
import unittest

from sss.records import file_sha256
from tools.residual import reader_substeps_switch_edits as edits, reader_substeps_switch_programs as programs
from tools.residual.reader_substeps_field_switch import FORKS, ROOT, SEEDS, exposure, report
from tools.residual.reader_substeps_switch_chart import TOTAL, chart, partition
from tools.residual.reader_substeps_switch_clock import history, summary


class FifthReading(unittest.TestCase):
    def test_sources_and_reproduction(self):
        pins = {
            "switch-24576-39936.jsonl": "768241eab5492b993168f5ccd1838e7938d7aebe26bf65d471fcaa48c03691f6",
            "switch-49152-64512.jsonl": "29f76eab7f0f8c295bd7c8089dbc99ae6c77da9b65164b431ccad63110f7bd20",
            "switch-clock-10.jsonl": "4e53dc5f10f78f0665e881713c3ea764f3b8b1af41c676cffdaea0da164e4697",
            "switch-programs-15360.json": "62da58f675a7c2abaf16de9445936599384d7a24c490a703ca7dc5435d73d830",
            "switch-locations-15360.svg": "bf53f7a6e0fbff6687bd2594b2e03ee1f83552d148700e08c156fd176538334e",
        }
        for file, pin in pins.items():
            self.assertEqual(file_sha256(ROOT/file), pin)
        groups = history(10)
        runs = {f: {s: [run for wave in groups for run in wave
                        if (run["design"]["fork"], run["design"]["seed"]) == (f, s)]
                    for s in SEEDS} for f in FORKS}
        clock = [json.loads(line) for line in (ROOT/"switch-clock-10.jsonl").read_bytes().splitlines()]
        record = json.loads((ROOT/"switch-programs-15360.json").read_bytes())
        body = (ROOT/"SWITCH-15360.md").read_text()
        self.assertIn(exposure(*(runs[f] for f in FORKS)), body)
        for tables in (summary(groups, clock), *(report(runs[f]) for f in FORKS),
                       programs.report(runs, record, 15360), edits.report(runs, 15360)):
            for section in tables.values():
                self.assertIn(section, body)
        data = {(seed, family, f): [partition(run["rows"][0]["scores"]["fresh"]["native"]["cells"][family], n)
                                    for run in runs[f][seed]]
                for f in FORKS for seed in SEEDS for family, n in TOTAL.items()}
        self.assertEqual((ROOT/"switch-locations-15360.svg").read_bytes(), chart(data, 15360).encode())
        for seed in SEEDS:
            for fork in FORKS:
                for family, n in TOTAL.items():
                    curve = data[seed, family, fork]
                    self.assertEqual(len(curve), 5)
                    self.assertTrue(all(sum(parts) == n for parts in curve))
