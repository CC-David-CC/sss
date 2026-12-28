"""Use synthetic private flags to exercise the full paired retention reduction."""

from copy import deepcopy
import unittest
from unittest.mock import patch

from sss.records import digest
from sss.suites.ascii_school.reader_substeps_order import grid
from tools.residual.reader_substeps import SIZES, aggregates
from tools.residual.reader_substeps_order_pairs import WIDTHS
from tools.residual.reader_substeps_order_replay import (
    READINGS, bindings, comparisons, historical, observations,
)


def example():
    folders, private, public = [], {}, {}
    for cell in grid():
        paths, chain, previous = [], [], {}
        parent = boundary = None
        for step in (24576, *READINGS):
            scores = {}
            for split, size in SIZES.items():
                families = {}
                for name, width in WIDTHS.items():
                    flags = [0]*(size//24*width)
                    if step != 24576:
                        flags[cell[2]] = 1
                        flags[4] = int(step != 61440)
                    families[name] = {"groups": flags}
                scores[split] = dict(native=dict(cells=families))
            cfg = dict(seed=cell[0], parent=parent, boundary=boundary, schedule="staged")
            if not historical(cell):
                cfg.update(schedule="order", block=[*cell, step])
            key = (*cell, step)
            parent, boundary = digest(key), digest(["model", key])
            row = dict(step=step, model=boundary, scores=scores)
            private[key] = dict(rows=[row], sha256=parent, design=cfg)
            paths.append(key)
            public_reading = deepcopy(private[key])
            aggregates(public_reading["rows"][0]["scores"], previous)
            if step != 24576:
                chain.append(public_reading)
        folders.append(paths)
        public[cell] = chain
    return folders, private, public


class RotationReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.paths, cls.private, cls.public = example()
        cls.bind = bindings(cls.public)
        cls.record = cls.reduce(cls.bind, cls.paths)

    @classmethod
    def reduce(cls, items, paths, override=None):
        def load(key):
            return deepcopy((override or cls.private)[key])

        with patch("tools.residual.reader_substeps_order_replay.read", side_effect=load):
            return observations(items, paths)

    def test_persistence_distinct_from_return(self):
        checked = comparisons(self.public, self.record)
        self.assertEqual(len(checked), 60)
        for row in checked.values():
            self.assertEqual((row["base"]["both"], row["base"]["returned"]), (1, 1))
            self.assertEqual((row["change"], row["sd"]), (0, 0))
        for pair in self.record["pairs"]:
            counts = pair["counts"]["fresh"]["omitted"]["pair"]
            self.assertEqual((counts["both"], counts["gained"], counts["lost"]), (0, 1, 1))

    def test_require_same_cell_and_field(self):
        for pos in (0, 1, 4):
            paths = deepcopy(self.paths)
            paths[0][pos] = paths[1][pos]
            with self.assertRaises(ValueError):
                self.reduce(self.bind, paths)
        with self.assertRaises(ValueError):
            self.reduce(self.bind[::-1], self.paths)

    def test_different_private_turnover(self):
        private = deepcopy(self.private)
        k = self.paths[0][4]
        cell = private[k]["rows"][0]["scores"]["validation"]["native"]["cells"]["familiar"]
        cell["groups"][0:4] = [0, 0, 0, 1]
        with self.assertRaises(ValueError):
            self.reduce(self.bind, self.paths, private)

    def test_incomplete_or_reordered_report(self):
        for mutate in (lambda p: p.pop(), lambda p: p.reverse(), lambda p: p[0].update(raw=[])):
            record = deepcopy(self.record)
            mutate(record["pairs"])
            with self.assertRaises(ValueError):
                comparisons(self.public, record)
        corrupt = deepcopy(self.record)
        corrupt["bindings"][0]["native"][3] = "1"*64
        with self.assertRaises(ValueError):
            comparisons(self.public, corrupt)
