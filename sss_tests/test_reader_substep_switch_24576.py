"""Check the eighth matched composition reading against the first sixteen waves."""

import json
import unittest

from tools.residual import reader_substeps_switch_pairs as pairs

from sss.records import file_sha256
from tools.residual import reader_substeps_switch_edits as edits, reader_substeps_switch_programs as programs
from tools.residual.reader_substeps_field_switch import FORKS, ROOT, SEEDS, exposure, report
from tools.residual.reader_substeps_switch_chart import TOTAL, chart, partition
from tools.residual.reader_substeps_switch_clock import history, summary


class EighthReading(unittest.TestCase):
    def test_sources_and_reproduction(self):
        pins = {
            "switch-24576-49152.jsonl": "193ebf644035a59762e98f5aef15b11341a6ec74680187541f35f04f228f7d84",
            "switch-49152-73728.jsonl": "620c9f3a2f6ad594136cf061e37a4e7d4eead1ad0f7870d1ad13efdb6e80dfa9",
            "switch-clock-16.jsonl": "661bc7bb30e110c8aa9ea5b8ae1e157b22b79b54d686078ec294411f41fc4437",
            "switch-programs-24576.json": "de5ae5944cc3c558409bc0125cb963c37b91a8a005e3c7ec1d0b593dc35b19c4",
            "switch-locations-24576.svg": "6921595b66d95845de3a272c60874d658d273b3bd808ef2bd3a350cfb72ea155",
            "switch-pairs-composition.json": "e21c33e304302714873ec149eaf92967e036a47dacbd5c9402521d0466f65dda",
        }
        for file, pin in pins.items():
            self.assertEqual(file_sha256(ROOT/file), pin)
        groups = history(16)
        runs = {f: {s: [run for wave in groups for run in wave
                        if (run["design"]["fork"], run["design"]["seed"]) == (f, s)]
                    for s in SEEDS} for f in FORKS}
        clock = [json.loads(line) for line in (ROOT/"switch-clock-16.jsonl").read_bytes().splitlines()]
        record = json.loads((ROOT/"switch-programs-24576.json").read_bytes())
        body = (ROOT/"SWITCH-24576.md").read_text()
        primary = json.loads((ROOT/"switch-pairs-composition.json").read_bytes())
        for section in pairs.report(runs, primary, "composition").values():
            self.assertIn(section, body)
        self.assertIn(pairs.sustained_rates(groups, clock, primary, "composition"), body)
        self.assertIn(exposure(*(runs[f] for f in FORKS)), body)
        # Keep the adjacent program breakdown separate from the primary intersection.
        for i, fork in enumerate(FORKS):
            kept = sum(runs[fork][s][-1]["rows"][0]["scores"]["fresh"]["native"]
                       ["cells"]["familiar"]["change"]["retained"] for s in SEEDS)
            mask = (0b1100, 0b0011)[i]
            ab = 0
            for seed in SEEDS:
                hist = record["seeds"][str(seed)]["panels"]["fresh"]["AB"]["patterns"]
                ab += sum(n for flags, n in enumerate(hist) if flags & mask == mask)
            self.assertIn(f"AB accounted for {ab:,} of {kept:,}", body)
        for tables in (summary(groups, clock), *(report(runs[f]) for f in FORKS),
                       programs.report(runs, record, 24576), edits.report(runs, 24576)):
            for section in tables.values():
                self.assertIn(section, body)
        data = {(seed, family, f): [partition(run["rows"][0]["scores"]["fresh"]["native"]["cells"][family], n)
                                    for run in runs[f][seed]]
                for f in FORKS for seed in SEEDS for family, n in TOTAL.items()}
        self.assertEqual((ROOT/"switch-locations-24576.svg").read_bytes(), chart(data, 24576).encode())
        for seed in SEEDS:
            for fork in FORKS:
                for family, n in TOTAL.items():
                    curve = data[seed, family, fork]
                    self.assertEqual(len(curve), 8)
                    self.assertTrue(all(sum(parts) == n for parts in curve))
