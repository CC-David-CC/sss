from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET

from sss.records import digest
from sss.suites.ascii_school.reader_context_choice import (
    MODES, PANELS, PINS, SCHEMA, choose, grade, observations, transition,
)
from sss.suites.ascii_school.reader_context_cues import bank
from sss_tests.test_reader_context_choice import emit, score
from tools.residual.reader_context_choice import ROOT, chart, check_run, detail, overview, render, trials


def fixture(seed):
    parent = json.loads((ROOT/"depth-rtx-12288"/f"{seed}-grouped-single.json").read_text())
    panels = {}
    for name, cases in bank().items():
        hits = {}
        p = {}
        for mode in MODES:
            items = observations(cases, mode)
            pred = choose(items, score, emit)
            row, hits[mode] = grade(cases, pred)
            if mode != "0":
                prev = str(int(mode)-1) if mode.isdigit() else "7"
                row["previous"] = transition(hits[prev], hits[mode])
            if mode not in ("0", "1"):
                row["one"] = transition(hits["1"], hits[mode])
            row.update(score_queries=2*sum(a is not None for i in items for _, a in i.examples),
                       final_queries=144, seconds=.5)
            p[mode] = row
        panels[name] = p
    return dict(schema=SCHEMA, seed=seed, parent=digest(parent), model=parent["rows"][-1]["model"],
                checkpoint=PINS[seed], trials=trials(), panels=panels,
                supplied=deepcopy(panels["same"]["1"]["answer"]), supplied_s=.2,
                runtime_s=15., peak_B=1000, score_queries=24192, final_queries=3312)


class Report(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = fixture(7612)

    def test_accounts_and_chart(self):
        self.assertEqual(check_run(self.record), 7612)
        data = {7612: self.record}
        fig = ET.fromstring(chart(data))
        labels = [item.text for item in fig.iter() if item.tag.endswith("}title")]
        self.assertIn("7612 same, 0 examples, answer 0/48", labels)
        self.assertIn("7612 other, 7 examples, rule 48/48", labels)
        self.assertEqual(len(labels), 33)
        for page in (overview(data), detail(data)):
            width = None
            for line in page.splitlines():
                if line.startswith("|"):
                    width = width or line.count("|")
                    self.assertEqual(line.count("|"), width)
                else:
                    width = None

    def test_no_unverified_or_conflicting_results(self):
        for change in (lambda p: p.update(checkpoint="b"*64),
                       lambda p: p.update(trials="c"*64),
                       lambda p: p.update(queries=[]),
                       lambda p: p.update(score_queries=12096),
                       lambda p: p.update(final_queries=0),
                       lambda p: p.update(runtime_s=181),
                       lambda p: p["panels"]["same"].pop("rotate"),
                       lambda p: p["panels"]["same"]["1"].update(score_queries=144),
                       lambda p: p["panels"]["same"]["1"].update(both=0),
                       lambda p: p["panels"]["other"]["missing"].update(ties=143),
                       lambda p: p["panels"]["other"]["reverse"]["margin"].update(u=0.),
                       lambda p: p["panels"]["same"]["4"]["margin"].update(w=float("nan")),
                       lambda p: p["panels"]["same"]["1"]["rule"].update(uv=0),
                       lambda p: p["panels"]["same"]["7"]["one"].update(gained=1)):
            record = deepcopy(self.record)
            change(record)
            with self.subTest(line=change.__code__.co_firstlineno), self.assertRaises(ValueError):
                check_run(record)

    def test_public_and_write_once(self):
        for child in ROOT.glob("choice-rtx-*"):
            render(child)
        with TemporaryDirectory() as temp:
            path = Path(temp)
            with self.assertRaisesRegex(ValueError, "Missing frozen"):
                render(path, False)
            (path/"7612.json").write_text(json.dumps(self.record))
            render(path, False)
            render(path)
            with self.assertRaises(FileExistsError):
                render(path, False)
            (path/"choice.svg").write_text("broken")
            with self.assertRaisesRegex(ValueError, "choice.svg"):
                render(path)
