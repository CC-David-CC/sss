"""Inspect every displayed branch on fictional inputs."""

from itertools import product
import unittest
from xml.etree import ElementTree

from tools.residual.reader_coast_figure import (
    COLUMNS, DISPLAY, N, OFFSETS, SEEDS, SPLITS, START, optimizer_step, plot,
)


def sample():
    series, moves = [], []
    for i, (s, arm, t) in enumerate(product(SEEDS, DISPLAY, OFFSETS)):
        k = i if t and arm != "frozen" else 0
        key = dict(seed=s, arm=arm, offset=t, step=START+t, opt_step=optimizer_step(arm, t))
        moves.append(dict(**key, relative=k/10000))
        for panel in SPLITS:
            x, y = k, (k+int(panel == "validation")) % 97
            series.append(dict(**key, panel=panel, n=N, b_returned=x, true_a=y, path=min(x, y),
                               strict=min(x, y)//3, AA=x, AB=y, BB=N-y))
    return series, moves


class CoastFigure(unittest.TestCase):
    def test_readings(self):
        rows, moves = sample()
        for p, t in product(SPLITS, OFFSETS):
            doc = ElementTree.fromstring(plot(rows[::-1], moves[::-1], p, t))
            texts = [node.text for node in doc.findall(".//{*}text")]
            numbers = [int(label) for label in texts if label.isdigit()]
            bars = [float(node.get("width")) for node in doc.findall(".//{*}rect")
                    if node.get("height") == "11" and node.get("fill") != "#d5e0e1"]
            expected = [v[k] for v in rows if v["panel"] == p and v["offset"] == t for k, _, _ in COLUMNS]
            self.assertEqual(numbers, expected)
            self.assertEqual([round(w*N/69) for w in bars], expected)
            self.assertEqual([label for label in texts if label.endswith("%")],
                             [f"{r['relative']:.4%}" for r in moves if r["offset"] == t])

    def test_controls_and_clocks(self):
        rows, moves = sample()
        for change in (dict(opt_step=4), dict(path=90), dict(AA=7), dict(panel="blind")):
            with self.assertRaises(ValueError):
                plot([dict(rows[0], **change), *rows[1:]], moves, "fresh")
        for bad in (moves[:-1], moves+[moves[0]], [dict(moves[0], relative=.1), *moves[1:]]):
            with self.assertRaises(ValueError):
                plot(rows, bad, "fresh")
