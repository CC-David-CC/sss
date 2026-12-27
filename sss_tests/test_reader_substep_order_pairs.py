"""The paired order audit must distinguish churn from a tie."""

import json
from statistics import stdev
from random import Random
import unittest

from sss.records import digest
from tools.residual.reader_substeps_fields import ROOT
from tools.residual.reader_substeps_order_pairs import (
    SIZES, WIDTHS, anchor, dispersion, paired, reduce_pair, rows,
)


class OrderPairs(unittest.TestCase):
    def test_table_spread_agrees_with_direct_count(self):
        rng = Random(7612)
        for width in WIDTHS.values():
            for probability in (0, .1, .5, .9, 1):
                a = [int(rng.random() < probability) for _ in range(48*width)]
                b = [int(rng.random() > probability) for _ in a]
                delta = [sum(b[i:i+width])-sum(a[i:i+width]) for i in range(0, len(a), width)]
                self.assertAlmostEqual(dispersion(paired(a, b, width), sum(a), sum(b), 48, width),
                                       stdev(delta))

    def test_matched_table_differences(self):
        a = [1]*36+[0]*72
        b = [0]*36+[1]*36+[0]*36
        c = paired(a, b, 36)
        self.assertEqual(c, dict(both=0, gained=36, lost=36, neither=36, up=1, down=1, squares=2592))
        self.assertEqual(dispersion(c, 36, 36, 3, 36), stdev([-36, 36, 0]))
        for patch in (dict(both=1), dict(up=2), dict(squares=1), dict(gained=True)):
            with self.assertRaises(ValueError):
                dispersion(dict(c, **patch), 36, 36, 3, 36)
        for bad in (b[:-1], b[1:]+[2], [True]*len(b)):
            with self.assertRaises(ValueError):
                paired(a, bad, 36)

    def test_matched_counts_and_bindings(self):
        def sample(x):
            return {panel: {k: [x, 1-x]+[0]*(n//24*w-2) for k, w in WIDTHS.items()}
                    for panel, n in SIZES.items()}

        a, b = sample(1), sample(0)
        cell = (7613, 7612, 2)
        old = dict(cell=[7613, 7612, 0], checkpoint="a"*64, parent="f"*64, hits_sha256=digest(a))
        new = dict(cell=list(cell), checkpoint="b"*64, parent="f"*64, hits_sha256=digest(b))
        record = reduce_pair(cell, old, new, a, b)
        scores = {p: dict(native=dict(cells={k: dict(stages=[dict(exact=1)]) for k in WIDTHS})) for p in SIZES}
        result = rows(cell, old, new, [scores, scores], record)
        self.assertEqual(len(result), 6)
        self.assertTrue(all(row[5:11] == (1, 1, 0, 0, 1, 1) for row in result))
        for patch in (dict(parent="d"*64), dict(cell=[7614, 7612, 2]), dict(checkpoint="a"*64)):
            with self.assertRaises(ValueError):
                reduce_pair(cell, old, dict(new, **patch), a, b)
        with self.assertRaises(ValueError):
            reduce_pair(cell, old, new, b, a)
        record["counts"]["fresh"]["omitted"]["both"] = 1
        with self.assertRaises(ValueError):
            rows(cell, old, new, [scores, scores], record)

    def test_excludes_replayed_flags_from_wrong_seed(self):
        def get(stem):
            return json.loads((ROOT / f"{stem}.json").read_bytes())

        first, last = (get(f"compare-7612-packet-staged-{s}") for s in (36864, 49152))
        record = anchor((7612, 7612, 0), first, last, get("order-reference-7612"))
        self.assertEqual(record["parent"], get("fields-7612-packet-staged")["sha256"])
        with self.assertRaises(ValueError):
            anchor((7612, 7612, 0), first, last, get("order-reference-7613"))

    def test_phase_and_initialization_interaction(self):
        from tools.residual.reader_substeps_order_pairs import common_grid

        counts = {(i, 7612, p): i-7612+p for i in (7612, 7613, 7614) for p in range(3)}
        self.assertTrue(all(r[-1] == 0 for r in common_grid(counts)))
        counts[7613, 7612, 1] += 9
        cells = common_grid(counts)
        self.assertEqual(cells[4], (7613, 1, 11, 5, 5, 3, 4))
        self.assertEqual(sum(r[-1] for r in cells), 0)
        del counts[7614, 7612, 1]
        with self.assertRaises(ValueError):
            common_grid(counts)
