"""Exercise pinned summaries without reconstructing a single historical prediction."""

from copy import deepcopy
import json
import unittest

from sss.records import digest
from sss.suites.ascii_school.learned.diagnose import ERRORS
from sss.suites.ascii_school.learned.statistics import trajectory
from tools.residual.learned.alternatives import ROOT, check_masks, render, verify_pin


class CompositionReport(unittest.TestCase):
    def test_receipt(self):
        for entry in json.loads((ROOT/"parents.json").read_bytes())[:18]:
            with self.subTest(arm=entry["source"]):
                report = json.loads((ROOT.parent/"reader-transfer/paired/substeps"/entry["source"]).read_bytes())
                scores = report["rows"][-1]["scores"]
                header = dict(entry=entry, code="a"*64, metadata="b"*64, replay=digest(scores))
                frozen = dict(id="d"*64, checkpoint=entry["checkpoint"], size=entry["size"],
                              metadata=header["metadata"], design=digest(report["design"]))
                self.assertEqual(verify_pin(header, frozen, "a"*64, "d"*64), scores)
                for name in ("metadata", "replay", "code"):
                    with self.assertRaises(ValueError):
                        verify_pin({**header, name: "0"*64}, frozen, "a"*64, "d"*64)

    def test_transitions_at_equal_totals(self):
        masks = {(t, t, op): dict(strict=t % 2 == 0, original=t % 2 == 0,
                                   crossing=op in {"AA", "BB"}) for op in ("AA", "AB", "BA", "BB")
                 for t in range(4)}
        other = deepcopy(masks)
        for t in (0, 1):
            other[t, t, "BA"].update(strict=t % 2 == 1, original=t % 2 == 1)
        yes, no = ("correct",)*2, ("BB", "tie")
        stats = trajectory(masks, other, [yes, no, yes, no], [no, yes, yes, no])
        self.assertEqual(stats["oracle"]["correct->BB"], 1)
        self.assertEqual(stats["own"]["correct->tie"], 1)
        for field in ("retained", "lost", "gained", "neither"):
            self.assertEqual(stats["omitted_original"][field], 1)
        self.assertEqual(stats["omitted_strict"]["delta"]["mean"], 0)
        by_group = {"familiar": dict(groups=[1, 0, 1, 0]*3), "omitted": dict(groups=[1, 0, 1, 0])}
        counts = {"fresh": dict(native=dict(cells=by_group))}
        check_masks(counts, {"fresh": (masks, None)})
        with self.assertRaisesRegex(ValueError, "group IDs"):
            check_masks(counts, {"fresh": (other, None)})

    def test_empty_trajectory(self):
        out = render(dict(completed=0, histories={"s": dict(status="PENDING")}, transitions={"t": None}))
        self.assertIn("| s | —", out)
        self.assertIn("| t | —", out)
        self.assertEqual(ERRORS, ("correct", "invalid", "AA", "AB", "BB", "tie", "none"))
