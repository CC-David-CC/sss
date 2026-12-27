"""Synthetic count accounting plus replay of any published depth cohorts."""

from copy import deepcopy
import json
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from sss.records import digest
from sss.suites.ascii_school.reader_context_depth import END, PREFIX_STEPS, STEPS, inputs, intermediate
from tools.residual.reader_context_depth_report import (
    CENSUS, EXTRA, at_budget, audit, chart, collect, crossing, order_pin, paired, prefix_plot,
    render, results, validate,
)

ROOT = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/substeps"


def population(n, step):
    hits = step*n//END
    score = dict(count=n, key=n, relation=n, row=n, exact=hits, symbol=hits,
                 stop=n, row_and_exact=hits, top_ties=0, row_mass=1., truth_mass=hits/n,
                 symbol_nll=1., distinct=1)
    if step:
        old = STEPS[STEPS.index(step)-1]*n//END
        score.update(location=dict(kept=n, lost=0, gained=0, neither=0),
                     answers=dict(kept=old, lost=0, gained=hits-old, neither=n-hits))
    return score


def fixture():
    reader = json.loads((ROOT/"ctx-rtx-96"/"7612.json").read_text())
    design = dict(schema="sss.reader-context-depth.v1", seed=7612,
                  cell="grouped-single", order=order_pin(7612, "grouped"), mini=False,
                  inputs=reader["inputs"], census=CENSUS, hardware="fixture", torch="1", cuda="0",
                  horizon=END, extra={k: digest([r.inputs() for r in v])
                                      for k, v in intermediate(inputs()[2]).items()})
    rows = []
    for step in STEPS:
        row = dict(step=step, model=digest(step), train_s=step, eval_s=step+1,
                   practice=population(1536, step), fresh=population(1152, step),
                   peak_allocated_B=1, peak_reserved_B=2)
        if step:
            row.update(answer_loss=1., route_loss=1., hint_loss=1., grad_norm=.2, objective=1.5)
        if step in PREFIX_STEPS:
            obs = reader["results"][0]["readings"][-1]
            row.update(probes=deepcopy(obs["probes"]), pairs=deepcopy(obs["pairs"]))
            if step == END:
                for n in (2, 4, 5, 6):
                    for name in ("related", "unrelated"):
                        row["probes"][name+str(n)] = row["probes"][name+"1"]
                        row["pairs"]["none->"+name+str(n)] = row["pairs"]["none->"+name+"1"]
                    row["pairs"][f"unrelated{n}->related{n}"] = row["pairs"]["unrelated1->related1"]
        rows.append(row)
    return dict(design=design, rows=rows, parameters=30451712, checkpoint="ab"*32,
                resumed_at=None, last_invocation_s=30000, max_rss_KiB=300)


class LongEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = fixture()

    def test_pair_and_crossing(self):
        copy = deepcopy(self.data)
        copy["design"]["cell"] = "grouped-open4"
        records = collect([self.data, copy])
        self.assertEqual(len(paired(records, "grouped-single", "grouped-open4")), 1)
        self.assertFalse(paired(records, "grouped-single", "grouped-open8"))
        self.assertEqual(crossing(copy["rows"], "exact")["step"], 6144)
        self.assertIsNone(crossing(copy["rows"], "exact", True))
        self.assertIn("Pending", results(records))
        ET.fromstring(chart(records))
        ET.fromstring(chart(records, True))
        with self.assertRaises(ValueError):
            collect([self.data, self.data])
        copy["rows"][0]["model"] = "ab"*32
        with self.assertRaises(ValueError):
            collect([self.data, copy])

    def test_equal_cost_and_endpoint_audit(self):
        grid = collect([self.data])
        rows = self.data["rows"]
        for seconds, expected in ((0, 0), (95.9, 0), (96, 96), (120, 96), (480, 288), (1e6, END)):
            self.assertEqual(at_budget(rows, seconds)["step"], expected)
        for bad in (-1, float("nan"), float("inf"), True):
            with self.assertRaises(ValueError):
                at_budget(rows, bad)
        self.assertIn("|9 at 96|27 at 288|27 at 288|", audit(grid))
        self.assertEqual(crossing(rows, "row", True)["step"], 96)
        self.assertIn("|864|288|0|0|+288|1152|0|0|", audit(grid))
        for text in (results(grid), audit(grid)):
            width = None
            for line in text.splitlines():
                if not line.startswith("|"):
                    width = None
                else:
                    width = width or line.count("|")
                    self.assertEqual(line.count("|"), width, line)
        svg = ET.fromstring(prefix_plot(grid))
        values = [el.text for el in svg.iter() if el.tag.endswith("}text")]
        self.assertEqual(values.count("Pending"), 17)
        self.assertIn("Compared with no examples", values)
        self.assertIn("Compared with a different table", values)

    def test_incomplete_and_inconsistent(self):
        for changes in ({"checkpoint": ""}, {"rows": self.data["rows"][:-1]},
                        {"parameters": 1234}, {"private": 1}):
            with self.assertRaises(ValueError):
                validate({**self.data, **changes})
        for k, v in (("order", "00"*32), ("extra", {}), ("mini", True)):
            bad = deepcopy(self.data)
            bad["design"][k] = v
            with self.assertRaises(ValueError):
                validate(bad)
        for key, value in (("location", {}), ("exact", -1), ("row", 0), ("row_mass", 2.)):
            bad = deepcopy(self.data)
            bad["rows"][-1]["fresh"][key] = value
            with self.assertRaises(ValueError):
                validate(bad)
        self.assertEqual(digest(self.data["design"]["extra"]), EXTRA)

    def test_depth_archives(self):
        for folder in ROOT.glob("depth-rtx-*"):
            if folder.is_dir():
                render(folder)
                ET.parse(folder/"training.svg")
                ET.parse(folder/"training-time.svg")
                ET.parse(folder/"prefix.svg")
