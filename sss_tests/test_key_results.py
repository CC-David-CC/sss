"""Adversarial checks on aggregate-only reports, independent of training."""

from copy import deepcopy
import csv
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from xml.etree.ElementTree import fromstring

from tools.residual.learned import key_results as k


def counts(practice, prior):
    views = ("base",) if practice else k.VIEWS
    n = 1536 if practice else 384
    row = dict(answers=n*len(views)//2, helper=0, strict=n//2 if practice else 0,
               per_episode=[48]*16 if practice else [0]*4,
               by_view=dict.fromkeys(views, n//2), both=dict.fromkeys(views[1:], 0),
               requests=n*len(views), action_loss=0.8)
    if prior:
        row["change"] = dict(retained=row["strict"], gained=0, lost=0,
                             neither=n-row["strict"], per_episode=row["per_episode"][:])
    return row


def example():
    result = {}
    for s in k.SEEDS:
        for m in k.LAYOUTS:
            for a in k.ARMS:
                settings = dict(protocol="sss.key-selection.v1", parameters=2377, batch=16, reader="symbolic",
                                layout=m, arm=a, seed=s, panels=dict.fromkeys(k.PANELS, "d"*64), torch="2.7.1")
                pts = {}
                for step in k.STEPS:
                    pt = dict(model="a"*64, seconds=dict(train=0.1, save_and_restore=0.2, eval=0.3),
                              panels={p: counts(p == "practice", step > 0) for p in k.PANELS})
                    if step in k.ENDS:
                        pt["ablations"] = {p: counts(False, False) for p in ("denied", "shifted")}
                    pts[str(step)] = pt
                result[k.tag(s, m, a)] = dict(settings=settings, points=pts,
                                               interval_seconds=dict.fromkeys(map(str, k.ENDS), 15.0))
    return result


class MatchedReports(unittest.TestCase):
    def test_complete_output(self):
        data = k.validate(example())
        with TemporaryDirectory() as d:
            folder = Path(d)/"reports"
            k.write(folder, data)
            self.assertEqual(json.loads((folder/"counts.json").read_bytes()), data)
            rows = list(csv.DictReader(StringIO((folder/"readings.csv").read_text())))
            self.assertEqual(len(rows), 24*17*3)
            self.assertEqual(len({(r["seed"], r["layout"], r["arm"], r["step"], r["split"])
                                  for r in rows}), len(rows))
            self.assertEqual(len(list(folder.glob("*.svg"))), 4)
            for svg in folder.glob("*.svg"):
                img = fromstring(svg.read_bytes())
                self.assertEqual(len(img.findall(".//{*}circle")), 24*17)
            with self.assertRaises(FileExistsError):
                k.write(folder, data)

    def test_reject_invalid_aggregates(self):
        good = example()
        for change in ("missing_arm", "extra", "version", "initial", "too_slow",
                       "loss", "unpaired", "weak_mask", "capacity", "mixed"):
            data = deepcopy(good)
            case = data["8212-flat-fade"]
            points = case["points"]
            panel = points["49152"]["panels"]["fresh"]
            if change == "missing_arm":
                del data["8214-aligned-shuffled"]
            elif change == "extra":
                case["unrequested"] = []
            elif change == "version":
                case["settings"]["torch"] = "1.0.0"
            elif change == "initial":
                points["3072"]["model"] = "b"*64
            elif change == "too_slow":
                points["6144"]["seconds"]["eval"] = 25
            elif change == "loss":
                panel["action_loss"] = float("nan")
            elif change == "unpaired":
                panel["change"]["retained"] = 1
            elif change == "weak_mask":
                points["12288"]["ablations"]["denied"]["both"]["switch"] = 2
            elif change == "capacity":
                case["settings"]["parameters"] = 2376
            elif change == "mixed":
                case["settings"]["panels"]["fresh"] = "e"*64
            with self.subTest(change=change), self.assertRaises(ValueError):
                k.validate(data)
