"""Tied histories cannot hide missing requests or a different reader."""

import unittest

from sss_tests.test_key_results import example
from tools.residual.learned import recorded_results as r


def score():
    return dict(requests=r.TOTAL, reads=2*r.TOTAL, valid_first=r.TOTAL,
                correct_key=r.TOTAL, correct_instruction=r.TOTAL//2,
                valid_final=r.TOTAL, answers=r.TOTAL//2, paths=r.TOTAL//2, strict=0,
                per_episode=[0]*12, by_view=dict.fromkeys(r.VIEWS, 576),
                both=dict.fromkeys(r.VIEWS[1:], 0))


def readout(counts):
    selectors = {}
    for name in counts:
        row = {}
        for step in ("9216", "12288", "36864", "49152"):
            point = dict(model=counts[name]["points"][step]["model"], real=score())
            if int(step) in r.ENDS:
                point.update(denied=score(), shifted=score(),
                             change=dict(retained=0, lost=0, gained=0, neither=1152, per_episode=[0]*12))
            row[step] = point
        selectors[name] = row
    return dict(reader=r.MODEL, parent=r.PARENT, recording=r.CENSUS, views=r.VIEWS[:],
                protocol="sss.key-selection.e3-query.v1", selectors=selectors, control=score())


class RecordedResults(unittest.TestCase):
    def test_rows(self):
        data = example()
        md = r.render(readout(data), data)
        self.assertEqual(md.count("| 821"), 24)
        self.assertIn("16,128 recorded lookups", md)

    def test_rejects_broken_joins(self):
        data = example()
        for error in ("reader", "panel", "reordered", "model", "count", "denied", "retention"):
            obj = readout(data)
            row = obj["selectors"]["8214-flat-fade"]["49152"]
            if error == "reader":
                obj["reader"] = "other"
            elif error == "panel":
                obj["recording"] = "other"
            elif error == "reordered":
                obj["views"].reverse()
            elif error == "model":
                row["model"] = "0"*64
            elif error == "count":
                row["real"]["reads"] -= 1
            elif error == "denied":
                row["denied"]["both"]["switch_query"] = 1
            elif error == "retention":
                row["change"]["lost"] = 1152
            with self.subTest(error=error), self.assertRaises(ValueError):
                r.join(obj, data)
