from copy import deepcopy
import unittest

from sss.records import file_sha256
from tools.residual.audit_t3_middle import ROOT, audit, verify


class MiddleEvidence(unittest.TestCase):
    def test_receipt(self):
        self.assertEqual(file_sha256(ROOT / "k2.json"),
                         "74abcd39d4e14752d53ee43ed852a7edbd6bb00f33f230f5644e5ad1f24d542b")
        block = audit()
        rows = [v["run"]["rounds"][-1] for v in block["middle"]]
        self.assertEqual([r["exact"] for r in rows], [2, 18, 10])
        self.assertEqual([r["fresh"] for r in rows], [2, 3, 2])
        for field in ("paired", "retained"):
            changed = deepcopy(block)
            changed["middle"][0]["run"]["rounds"][4][field] = -1
            with self.assertRaises(ValueError):
                verify(changed)
        block["middle"][1]["probe"]["candidate"] = "b"*64
        with self.assertRaises(ValueError):
            verify(block)
