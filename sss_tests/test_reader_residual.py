from copy import deepcopy
import unittest

from tools.residual.reader_residual import check_pair


class Residual(unittest.TestCase):
    def test_first_symbol(self):
        d = dict(flips=48, donor=48, original=0, distinct=12, donor_margin=1., donor_minus_original=2.)
        z = dict(block=8, base=48, inherit=48, retain=0, retain_given_correct=0,
                 inherit_given_correct=48, forward=d, reverse=deepcopy(d))
        check_pair(z, False)
        with self.assertRaises(ValueError):
            check_pair(z, True)
        z["reverse"]["flips"] -= 1
        with self.assertRaisesRegex(ValueError, "final read"):
            check_pair(z, False)

    def test_nine_sealed_readers(self):
        import json
        from pathlib import Path
        from sss.records import file_sha256
        from tools.residual.reader_residual import audit

        folder = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired"
        for block, checksum in enumerate(("dcaf8a0fa1e8c442322ac816047959bf6b175f02e4e0fc08f13719afbe61dc2a",
                                          "b6a0fceac18b6aea03c0243fa09d25065afc3d8128480842236a44ac7cd8951e",
                                          "e3e154d5f1c1faa408725a39c8a7cb573c23d91995e89bfe3dcc553044e0cd43"), 1):
            path = folder/f"residual{block}.jsonl"
            self.assertEqual(file_sha256(path), checksum)
            runs = list(map(json.loads, path.read_bytes().splitlines()))
            audit(runs, block)
            self.assertTrue(all(r["first_eligible"] is None and not any(r["cpu_minus_gpu"].values())
                                for r in runs))
            if block == 1:
                edits = runs[0]["edits"]
                self.assertEqual([edits[k]["cuts"][2]["inherit"] for k in ("key", "relation", "needed")],
                                 [14, 12, 13])
            runs[0]["first_eligible"] = 2
            with self.assertRaisesRegex(ValueError, "Bad gate"):
                audit(runs, block)
