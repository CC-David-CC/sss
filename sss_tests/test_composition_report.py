"""Exercise pinned summaries without reconstructing a single historical prediction."""

from copy import deepcopy
import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from sss.records import digest, file_sha256
from tools.residual.learned.attest import attest, strip_change
from sss.suites.ascii_school.learned.diagnose import ERRORS
from sss.suites.ascii_school.learned.statistics import trajectory
from tools.residual.learned.alternatives import ROOT, by_order, check_masks, order_change, render, verify_pin


class CompositionReport(unittest.TestCase):
    def test_receipt(self):
        for entry in json.loads((ROOT/"parents.json").read_bytes())[:18]:
            with self.subTest(arm=entry["source"]):
                report = json.loads((ROOT.parent/"reader-transfer/paired/substeps"/entry["source"]).read_bytes())
                scores = report["rows"][-1]["scores"]
                self.assertNotIn("groups", scores["fresh"]["native"]["cells"]["familiar"])
                header = dict(entry=entry, code="a"*64, metadata="b"*64, replay="c"*64)
                authority = dict(id="d"*64, metadata=header["metadata"], raw="c"*64,
                                 reduced=digest(strip_change(scores)), membership={}, model=entry["model"],
                                 step=entry["step"])
                frozen = dict(id="d"*64, checkpoint=entry["checkpoint"], size=entry["size"],
                              metadata=header["metadata"], design=digest(report["design"]))
                self.assertEqual(verify_pin(header, frozen, "a"*64, "d"*64, authority), {})
                for name in ("metadata", "replay", "code"):
                    with self.assertRaises(ValueError):
                        verify_pin({**header, name: "0"*64}, frozen, "a"*64, "d"*64, authority)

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
        counts = {"fresh": {k: digest(v["groups"]) for k, v in by_group.items()}}
        check_masks(counts, {"fresh": (masks, None)})
        with self.assertRaisesRegex(ValueError, "group IDs"):
            check_masks(counts, {"fresh": (other, None)})

    def test_empty_trajectory(self):
        out = render(dict(completed=0, histories={"s": dict(status="PENDING")}, transitions={"t": None}))
        self.assertIn("| s | —", out)
        self.assertIn("| t | —", out)
        self.assertEqual(ERRORS, ("correct", "invalid", "AA", "AB", "BB", "tie", "none"))

    def test_compressed_private_source(self):
        design = dict(steps=[49152])
        cells = {"familiar": {"groups": [1, 0, 0]}, "omitted": {"groups": [0]}}
        original = {"fresh": dict(native=dict(cells=cells))}
        row = dict(step=49152, scores=original, model="e"*64)
        with TemporaryDirectory() as parent:
            root = Path(parent)
            path, frame = root/"run.json", root/"step-49152.json.gz"
            path.write_text(json.dumps(dict(design=design, sha256="d"*64, row_digests=[digest(row)])))
            frame.write_bytes(gzip.compress(json.dumps(row).encode()))
            pin = dict(metadata=file_sha256(path), design=digest(design), checkpoint="d"*64, id="a"*64)
            proof = attest(root, pin)
            self.assertEqual(proof["membership"]["fresh"]["omitted"], digest([0]))
            self.assertEqual(proof["raw"], digest(original))
            self.assertNotEqual(proof["raw"], proof["reduced"])
            reduced = {k: dict(membership=dict(n=len(v["groups"]), strict=sum(v["groups"])),
                               change={"retained": 0}) for k, v in cells.items()}
            self.assertEqual(proof["reduced"], digest(strip_change(
                {"fresh": dict(native=dict(cells=reduced))})))
            cells["familiar"]["groups"] = [0, 0, 1]
            frame.write_bytes(gzip.compress(json.dumps(row).encode()))
            with self.assertRaises(ValueError):
                attest(root, pin)

    def test_acquisition_is_order_specific(self):
        first = {(0, key, op): dict(original=op == "AA", three=op == "AA" and key == 0,
                                    strict=False, crossing=op in ("AA", "BB"))
                 for op in ("AA", "AB", "BB", "BA") for key in (0, 1)}
        last = deepcopy(first)
        for key, row in last.items():
            row["original"] = key[2] == "AB"
            row["three"] = key[2] == "AB" and key[1] == 1
        a, b = by_order(first), by_order(last)
        self.assertEqual(sum(c["original"] for c in a.values()), sum(c["original"] for c in b.values()))
        self.assertEqual(a["AA"]["original"], 2)
        self.assertEqual(a["AA"]["strict"], 0)
        self.assertFalse(b["BA"]["practiced"])
        changes = order_change(first, last)
        self.assertEqual(changes["AA"]["original"]["lost"], 2)
        self.assertEqual(changes["AB"]["original"]["gained"], 2)
        self.assertEqual(changes["BA"]["strict"]["retained"], 0)
        self.assertEqual(changes["AA"]["three"]["lost"], 1)
        self.assertEqual(changes["AB"]["three"]["gained"], 1)
        impossible = deepcopy(first)
        impossible[0, 1, "AA"]["strict"] = True
        with self.assertRaises(ValueError):
            by_order(impossible)
        mismatch = deepcopy(last)
        mismatch[0, 2, "AA"] = mismatch.pop((0, 0, "AA"))
        with self.assertRaises(ValueError):
            by_order(mismatch)
        last.pop((0, 0, "AA"))
        with self.assertRaises(ValueError):
            by_order(last)
