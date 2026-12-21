import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tools.residual.row_report import (
    BATCH,
    LATE,
    LAYER,
    PIN,
    RATE,
    ROW_REFERENCE,
    STEPS,
    WEIGHT,
    check,
    report,
)


class Matched(unittest.TestCase):
    def test_boundary(self):
        cfg = {
            "seed": 4201,
            "arm": "J",
            "revision": ROW_REFERENCE,
            "layer": LAYER,
            "rate": RATE,
            "weight": WEIGHT,
            "steps": STEPS,
            "batch": BATCH,
            "depth": 1,
            "parent": LATE[4201],
            "bank": PIN,
        }
        check(cfg, 4201, "J")
        for key in cfg:
            with self.subTest(key=key), self.assertRaises(ValueError):
                check(cfg | {key: None}, 4201, "J")

    def test_duplicate(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "partial.json"
            p.write_text("[" + ",".join(['{"seed":4201,"arm":"J"}'] * 15) + "]")
            with self.assertRaisesRegex(ValueError, "Incomplete replay"):
                report(None, None, p)
