"""Check the fourth matched composition reading against the first eight waves."""

import json
import unittest

from sss.records import file_sha256
from tools.residual import reader_substeps_switch_edits as edits, reader_substeps_switch_programs as programs
from tools.residual.reader_substeps_field_switch import FORKS, ROOT, SEEDS, exposure, report
from tools.residual.reader_substeps_switch_chart import TOTAL, chart, partition
from tools.residual.reader_substeps_switch_clock import history, summary


class FourthReading(unittest.TestCase):
    def test_sources_and_reproduction(self):
        pins = {
            "switch-24576-36864.jsonl": "7a0b0a679f5fdcf80b1701c697717c9eb32f982e3676badf85aacc9a254192fe",
            "switch-49152-61440.jsonl": "e4d23d9f6b5f4f90a9617c634ab5804a668e6c51fe594da8d98c7fc340ba1260",
            "switch-clock-8.jsonl": "2f0db83f8b0464b7c00e973a46d1d4e4a3267e48c86acdc9f173c1a451d1be80",
            "switch-programs-12288.json": "d5d9386a7e88eb234a76f0d8018995fb3937bc57c7f9f6a14c0102be16893b86",
            "switch-locations-12288.svg": "ef9923d5bd6c020435c11bcade1f1390dd08bebf3f3d6e78ded387571eeba948",
        }
        for file, pin in pins.items():
            self.assertEqual(file_sha256(ROOT/file), pin)
        groups = history(8)
        runs = {f: {s: [run for wave in groups for run in wave
                        if (run["design"]["fork"], run["design"]["seed"]) == (f, s)]
                    for s in SEEDS} for f in FORKS}
        clock = [json.loads(line) for line in (ROOT/"switch-clock-8.jsonl").read_bytes().splitlines()]
        record = json.loads((ROOT/"switch-programs-12288.json").read_bytes())
        body = (ROOT/"SWITCH-12288.md").read_text()
        self.assertIn(exposure(*(runs[f] for f in FORKS)), body)
        for tables in (summary(groups, clock), *(report(runs[f]) for f in FORKS),
                       programs.report(runs, record, 12288), edits.report(runs, 12288)):
            for section in tables.values():
                self.assertIn(section, body)
        data = {(seed, family, f): [partition(run["rows"][0]["scores"]["fresh"]["native"]["cells"][family], n)
                                    for run in runs[f][seed]]
                for f in FORKS for seed in SEEDS for family, n in TOTAL.items()}
        self.assertEqual((ROOT/"switch-locations-12288.svg").read_bytes(), chart(data, 12288).encode())
        for seed, exact in zip(SEEDS, (44, 6, 7), strict=True):
            self.assertEqual(data[seed, "omitted", 49152][-1][:3], (0, exact, 0))
            cell = runs[49152][seed][-1]["rows"][0]["scores"]["fresh"]["native"]["cells"]["omitted"]
            self.assertEqual(cell["membership"]["strict"], 0)
