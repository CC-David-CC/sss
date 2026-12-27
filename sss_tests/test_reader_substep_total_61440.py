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
            "switch-24576-58368.jsonl": "8d4d3e9a13ad9d95766115997881b84208cc6fb503dc90ad796ef562b9de063f",
            "switch-24576-61440.jsonl": "6f46a3910755a29c068e49bc20f8fb07e76e3e40977bcf5cb33cd4c50440c19e",
            "switch-clock-20.jsonl": "b1975f486e78da99b95d0e6d024293938866a6d0be0b2278425746481d66de18",
            "switch-total-61440.svg": "69049db120bbbec022e21816c664c93638a1b93143d0b772be413ac1da3efb33",
        }.items():
            self.assertEqual(file_sha256(ROOT/name), pin)
        body = (ROOT/"TOTAL-61440.md").read_text()
        groups = history(20)
        for seed in SEEDS:
            rows = {b["design"]["fork"]: b["rows"][0]["scores"]["fresh"]["native"]["cells"]
                    for wave in groups for b in wave
                    if b["design"]["seed"] == seed and b["rows"][0]["step"] == 61440}
            pair = [rows[f]["familiar"]["stages"][-1] for f in FORKS]
            values = [seed, *(s["exact"] for s in pair),
                      *(s["edits"][k]["both"] for k in ("key", "order") for s in pair)]
            self.assertIn("|"+"|".join(map(str, values))+"|", body)
            for f in FORKS:
                self.assertEqual(rows[f]["omitted"]["membership"]["strict"], 0)
        timeline = [json.loads(r) for r in (ROOT/"switch-clock-20.jsonl").read_text().splitlines()]
        self.assertEqual(timeline[:-2], [json.loads(r) for r in
                         (ROOT/"switch-clock-18.jsonl").read_text().splitlines()])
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
        data = series(61440, total=True)
        image = chart(data, 61440, total=True)
        self.assertEqual(image.encode(), (ROOT/"switch-total-61440.svg").read_bytes())
        for fork in FORKS:
            self.assertIn(f"switch {fork}, 61440 total updates, {61440-fork} composition updates", image)
        with self.assertRaises(ValueError):
            series(61440)
        with self.assertRaises(ValueError):
            series(49152, total=True)
