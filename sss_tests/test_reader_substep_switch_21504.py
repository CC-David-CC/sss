"""Check the seventh matched composition reading against the first fourteen waves."""

import json
import unittest

from sss.records import file_sha256
from tools.residual import reader_substeps_switch_edits as edits, reader_substeps_switch_programs as programs
from tools.residual.reader_substeps_field_switch import FORKS, ROOT, SEEDS, exposure, report
from tools.residual.reader_substeps_switch_chart import TOTAL, chart, partition
from tools.residual.reader_substeps_switch_clock import history, summary


class SeventhReading(unittest.TestCase):
    def test_sources_and_reproduction(self):
        pins = {
            "switch-24576-46080.jsonl": "ad9a36566d21387025761dc5d0c268f5b5776916e3afab5b2ffaa6df557765bb",
            "switch-49152-70656.jsonl": "cab305cfb940b146d14dafefbf313802e04059d599b4d4c89392f4c5c526f942",
            "switch-clock-14.jsonl": "c3fbbdcbc490add6cf48b95a76c1fd5266dfbe5195560776ecc7654e8f4b9d95",
            "switch-programs-21504.json": "a73b0fc4155a1fb6d3efc95962beb4cb38c3e0e66a16a3ad8f5673467840d5ce",
            "switch-locations-21504.svg": "b4b29501d1a585d4ff66da417ac921b9ed3d715e0ccc2f9ac31f471a4d213d59",
        }
        for file, pin in pins.items():
            self.assertEqual(file_sha256(ROOT/file), pin)
        groups = history(14)
        runs = {f: {s: [run for wave in groups for run in wave
                        if (run["design"]["fork"], run["design"]["seed"]) == (f, s)]
                    for s in SEEDS} for f in FORKS}
        clock = [json.loads(line) for line in (ROOT/"switch-clock-14.jsonl").read_bytes().splitlines()]
        record = json.loads((ROOT/"switch-programs-21504.json").read_bytes())
        body = (ROOT/"SWITCH-21504.md").read_text()
        self.assertIn(exposure(*(runs[f] for f in FORKS)), body)
        for tables in (summary(groups, clock), *(report(runs[f]) for f in FORKS),
                       programs.report(runs, record, 21504), edits.report(runs, 21504)):
            for section in tables.values():
                self.assertIn(section, body)
        data = {(seed, family, f): [partition(run["rows"][0]["scores"]["fresh"]["native"]["cells"][family], n)
                                    for run in runs[f][seed]]
                for f in FORKS for seed in SEEDS for family, n in TOTAL.items()}
        self.assertEqual((ROOT/"switch-locations-21504.svg").read_bytes(), chart(data, 21504).encode())
        for seed in SEEDS:
            for fork in FORKS:
                for family, n in TOTAL.items():
                    curve = data[seed, family, fork]
                    self.assertEqual(len(curve), 7)
                    self.assertTrue(all(sum(parts) == n for parts in curve))
