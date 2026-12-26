import json
import unittest

from sss.records import file_sha256
from tools.residual.reader_interface import ROOT, audit, check


class Alphabet(unittest.TestCase):
    def test_interventions(self):
        path = ROOT/"paired/interface.jsonl"
        self.assertEqual(file_sha256(path), "195874009bd8aa84a43e1713b8e6fefa152159da98e4a421bbf7c26be9a41265")
        rows = list(map(json.loads, path.read_bytes().splitlines()))
        flags = audit(rows)
        self.assertEqual(len(flags), 18)
        main = [(r, flag) for r, flag in zip(rows, flags) if r["cell"] == "packet_off"]
        self.assertEqual([f["reference"] for r, f in main], [True, False, True])
        self.assertTrue(all(f["rescue_margin"] for r, f in main))
        for r, _ in main:
            self.assertEqual(r["results"]["atoms"]["native3"]["strict"], 48)
            self.assertEqual(r["results"]["atoms"]["higher"]["strict"], 0)
        run = json.loads((ROOT/"paired/curves.jsonl").read_bytes().splitlines()[0])
        rows[0]["results"]["rotations"].pop()
        with self.assertRaisesRegex(ValueError, "rotations"):
            check(rows[0], run)
        rows[0]["model"] = "other"
        with self.assertRaisesRegex(ValueError, "model"):
            check(rows[0], run)
