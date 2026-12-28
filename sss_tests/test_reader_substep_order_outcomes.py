"""Check every scheduled reading and the role of the common comparison."""

from copy import deepcopy
import json
from unittest import TestCase
from unittest.mock import patch

from sss.suites.ascii_school.reader_substeps_order import grid
from tools.residual.reader_substeps_order_outcomes import (
    ROOT, SIZES, WIDTHS, common, location_counts, persistence, readings, report,
)
from tools.residual.reader_substeps_order_replay import bindings, observations
from .test_reader_substep_order_replay import example


class Outcome(TestCase):
    def test_original_comparison(self):
        run = json.loads((ROOT/"order-7612-7612-2-49152.json").read_bytes())
        scores, probes, controls, gates = readings((7612, 7612, 2), [run])
        self.assertEqual(list(map(len, (scores, probes, controls, gates))), [6, 12, 6, 1])
        q, = [v for v in scores if v["panel"] == "fresh" and v["orders"] == "omitted"]
        self.assertEqual([q[k] for k in ("first", "second", "both", "joint", "exact", "strict")],
                         [546, 443, 441, 423, 428, 283])
        self.assertEqual(q["symbol_min"], q["symbol_max"])
        self.assertEqual((q["key_order_min"], q["key_order_max"]), (283, 283))
        self.assertTrue(all(v["solver_strict"] == v["solver_exact"] for v in controls))
        cell = deepcopy(run["rows"][-1]["scores"]["fresh"]["native"]["cells"]["omitted"])
        cell["membership"]["strict"] += 1
        with self.assertRaises(ValueError):
            location_counts(cell, 576)

    def test_common_grid_per_program_and_panel(self):
        rows = [dict(init=i, stream=s, phase=p, panel=panel, orders=k, exact=i-7612+2*p)
                for i, s, p in grid() for panel in SIZES for k in WIDTHS]
        cells = common(rows, ("exact",))
        self.assertEqual(len(cells), 54)
        for r in cells:
            self.assertEqual((r["low"], r["high"]), (2*r["phase"], 2*r["phase"]+2))
            self.assertEqual(r["overall"], 3)
            self.assertEqual(r["row_mean"], r["init"]-7612+2)
        with self.assertRaises(ValueError):
            common(rows[:-1], ("exact",))

    def test_count_base_once(self):
        folders, data, public = example()
        with patch("tools.residual.reader_substeps_order_replay.read", side_effect=data.__getitem__):
            proof = observations(bindings(public), folders)
        results, pairs = persistence(public, proof)
        self.assertEqual(len({(q["init"], q["stream"], q["phase"], q["panel"], q["orders"])
                              for q in results}), 90)
        self.assertTrue(all(r["fraction"] == .5 for r in results))
        self.assertTrue(all(p["tied"] == p["n"]//WIDTHS[p["orders"]] for p in pairs))
        with self.assertRaises(ValueError):
            report(public, 61440, proof)
        with self.assertRaises(ValueError):
            report(public, 73728)
