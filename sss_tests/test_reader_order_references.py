"""Frozen comparison anchors. Private original-success flags stay off the public path."""

import json
from math import isfinite
import unittest

from sss.records import file_sha256
from tools.residual.reader_substeps_fields import ROOT
from tools.residual.reader_substeps_phase import pin, reference_rng


RECEIPTS = {
    7612: "2bc9ec9e85e9838b13136f433743cd19022d5b1783fcfdc4f8db9d85cdf16c26",
    7613: "197782619fbfddb01451b4923021d0f20c4e3f066f5f37e988a5ae880989c0f6",
    7614: "0ad9f54fb92d411c9ab7583fab9323654b9ac27824fd63d2cf678b1a85c7d87f",
}


class OrderReferences(unittest.TestCase):
    def test_archived_reference_and_scores(self):
        report = (ROOT / "ORDER-REFERENCES.md").read_text(encoding="utf-8")
        for seed, sha in RECEIPTS.items():
            with self.subTest(seed=seed):
                path = ROOT / f"order-reference-{seed}.json"
                self.assertEqual(file_sha256(path), sha)
                ref = json.loads(path.read_bytes())
                self.assertEqual(set(ref), set(
                    "seed stream phase step model checkpoint panels order native rng "
                    "setup_s replay_s hits_sha256 file_sha256".split()))
                reference_rng(ref, seed)
                for name in ("hits_sha256", "file_sha256"):
                    self.assertTrue(pin(ref[name]))
                old = json.loads((ROOT / f"compare-{seed}-packet-staged-49152.json").read_bytes())
                self.assertEqual(old["archive"]["sha256"], ref["checkpoint"])
                self.assertEqual(old["sha256"], ref["checkpoint"])
                self.assertEqual(old["design"]["order"], ref["order"])
                row = old["rows"][-1]
                self.assertEqual(row["model"], ref["model"])
                self.assertEqual(row["step"], ref["step"])
                cells = row["scores"]["fresh"]["native"]["cells"]
                fields = [str(seed)]
                for name in ("familiar", "omitted"):
                    stage = cells[name]["stages"][-1]
                    fields.extend(str(stage[k]) for k in ("exact", "strict"))
                for key in ("setup_s", "replay_s"):
                    self.assertTrue(isfinite(ref[key]) and ref[key] > 0)
                    fields.append(f"{ref[key]:.3f}")
                self.assertIn("|" + "|".join(fields) + "|", report.splitlines())
