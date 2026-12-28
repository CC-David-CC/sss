"""Check every chart cell using varied fictional counts."""

from itertools import product
import unittest
from xml.etree import ElementTree

from tools.residual.reader_signal_figure import COLUMNS, N, OFFSETS, SEEDS, SIGNALS, SPLITS, START, plot


def chart_rows():
    records = []
    for idx, (s, p, a, t) in enumerate(product(SEEDS, SPLITS, SIGNALS, OFFSETS)):
        k = 0 if not t else idx
        x, y = k % 97, (3*k+7) % 97
        records.append(dict(seed=s, panel=p, arm=a, offset=t, step=START+t, n=N, b_returned=x, true_a=y,
                            path=min(x, y), strict=min(x, y)//2, AA=k % 77, AB=(2*k) % 97, BB=96-k % 97))
    return records


class Figure(unittest.TestCase):
    def test_all_bars_and_counts(self):
        records = chart_rows()
        for p, t in product(SPLITS, OFFSETS):
            doc = ElementTree.fromstring(plot(reversed(records), p, t))
            labels = [e.text for e in doc.findall(".//{*}text") if e.text.isdigit()]
            bars = [float(e.get("width")) for e in doc.findall(".//{*}rect")
                    if e.get("height") == "11" and e.get("fill") != "#d6e1e1"]
            expected = [r[k] for r in records if (r["panel"], r["offset"]) == (p, t)
                        for k, _, _ in COLUMNS]
            self.assertEqual(list(map(int, labels)), expected)
            self.assertEqual([round(w*N/77) for w in bars], expected)

    def test_cannot_hide_damage_on_the_other_panel(self):
        rows = chart_rows()
        for bad in (dict(n=95), dict(offset=55), dict(step=0), dict(path=97),
                    dict(true_a=1, b_returned=0, path=1), dict(panel="test")):
            with self.assertRaises(ValueError):
                plot([dict(rows[0], **bad), *rows[1:]], "fresh")
        for invalid in (rows[:-1], rows+[rows[1]]):
            with self.assertRaises(ValueError):
                plot(invalid, "validation")
        with self.assertRaises(ValueError):
            plot(rows, "fresh", 16)
