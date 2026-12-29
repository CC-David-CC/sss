"""Check bar counts and labels independently of reader inference."""

from itertools import product
import unittest
from xml.etree import ElementTree

from tools.residual.reader_relabel_figure import chart
from tools.residual.reader_relabel import METRICS, NAMES, POLICIES
from tools.residual.reader_relabel_tables import PANELS, SEEDS, STARTS


def examples():
    for s, k, p, a, c in product(STARTS, SEEDS, PANELS, NAMES, POLICIES):
        # Fictional exact, row and trace counts all coincide on purpose.
        swapped = c == "global" or c == "to_ab" and a == "BA" or c == "to_ba" and a == "AB"
        value = 576 if (a == "BA") == swapped else 0
        yield dict(switch=s, seed=k, panel=p, program=a, policy=c, n=576, **dict.fromkeys(METRICS, value))


def bars(svg):
    root = ElementTree.fromstring(svg)
    assert root.get("aria-labelledby") == "title desc"
    return [(el[0].text, el[2].get("width"), el[3].text)
            for el in root.findall("{*}g/{*}g")]


class Charts(unittest.TestCase):
    def test_order_and_scale(self):
        rows = list(examples())
        for style, size in (("locations", 48), ("groups", 72)):
            for p in PANELS:
                result = chart(rows, p, style)
                self.assertEqual(chart(reversed(rows), p, style), result)
                self.assertIn(p.title()+" panel", result)
                self.assertIn("73,728", result)
                shown = bars(result)
                self.assertEqual(len(shown), size)
                self.assertIn("24576 / 7612 / BA", shown[0][0])
                self.assertIn("49152 / 7614 /", shown[-1][0])
                self.assertEqual(set((float(w), n) for _, w, n in shown), {(0., "0"), (186., "576")})
                self.assertEqual([n for _, _, n in shown[:3]],
                                 ["0", "576", "576" if style == "groups" else "0"])

    def test_partial_score_changes_only_the_requested_bar(self):
        rows = list(examples())
        next(r for r in rows if r["panel"] == "fresh" and r["program"] == "BA"
             and r["policy"] == "to_ab")["strict"] = 518
        group = bars(chart(rows, "fresh", "groups"))[2]
        self.assertEqual(group[2], "518")
        self.assertAlmostEqual(float(group[1]), 518*186/576, delta=.001)
        self.assertEqual(bars(chart(rows, "validation", "groups"))[2][2], "576")

    def test_no_defaults(self):
        rows = list(examples())
        for bad in (rows[:-1], rows+rows[:1], [dict(rows[0], n=48)]+rows[1:],
                    [dict(rows[0], first=577)]+rows[1:], [dict(rows[0], first=0)]+rows[1:],
                    [dict(rows[0], first_trace=1)]+rows[1:]):
            with self.assertRaises(ValueError):
                chart(bad, "fresh", "locations")
        for p, kind in (("blind", "groups"), ("fresh", "answer")):
            with self.assertRaises(ValueError):
                chart(rows, p, kind)
