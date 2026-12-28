"""Check both milestone charts against small synthetic traces."""

from copy import deepcopy
import unittest
from xml.etree import ElementTree

from tools.residual.reader_substeps_lag_chart import FIRST, MILESTONES, SEEDS, STEP, plot


def fixture(end):
    def cell(n, exact, retained):
        return dict(stages=[dict(exact=exact)], membership=dict(n=n, strict=retained),
                    change=dict(retained=retained))

    def block(seed, step):
        practice = cell(2304, 2304, 0)
        fresh = dict(familiar=cell(1728, 864, 432), omitted=cell(576, 576, 0))
        scores = dict(practice=dict(native=dict(cells=dict(familiar=practice))),
                      fresh=dict(native=dict(cells=fresh)))
        return dict(design=dict(seed=seed), rows=[dict(step=step, scores=scores)])

    return {s: [block(s, t) for t in range(FIRST, end+1, STEP)] for s in SEEDS}


class LagChart(unittest.TestCase):
    def test_axes_and_first_pair(self):
        for end in MILESTONES:
            xml = ElementTree.fromstring(plot(fixture(end), end))
            lines = [e.get("points").split() for e in xml.findall(".//{*}polyline")][4:]
            self.assertEqual(len(lines), 12)
            n = (end-FIRST)//STEP+1
            for i, points in enumerate(lines):
                self.assertEqual(len(points), n-int(i % 4 >= 2))
                self.assertEqual({float(p.split(",")[1]) for p in points},
                                 {(156, 240, 522, 564)[i % 4]})
            ticks = [int(e.get("x")) for e in xml.findall(".//{*}text") if e.get("y") == "593"]
            self.assertEqual(len(ticks), 9)
            self.assertGreaterEqual(min(b-a for a, b in zip(ticks, ticks[1:])), 80)
            self.assertLessEqual(max(ticks)+35, int(xml.get("width")))

    def test_require_matching_seed_and_retained_count(self):
        end = MILESTONES[0]
        base = fixture(end)
        for field in ("seed", "size", "strict"):
            runs = deepcopy(base)
            block = runs[7612][-1]
            m = block["rows"][-1]["scores"]["fresh"]["native"]["cells"]["familiar"]["membership"]
            if field == "seed":
                block["design"]["seed"] = 7613
            else:
                m["n" if field == "size" else "strict"] -= 1
            with self.assertRaises(ValueError):
                plot(runs, end)
