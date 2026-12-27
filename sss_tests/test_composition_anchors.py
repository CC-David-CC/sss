"""Test sealed joins on disposable generated tables without reading a model."""

from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from sss.suites.ascii_school.reader_compose import KEYS, Request, SINGLE
from sss.suites.ascii_school.reader_substeps import FIELDS, field, panels
from tools.residual.learned.anchors import require_reference, score_tape, summarize


def perfect(cases):
    return {str(p): [[[[list(field(Request(rows, k, op), p)[1]) for k in KEYS]
                       for op in SINGLE] for rows in pair] for pair in cases] for p in FIELDS}


class SealedTape(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = panels()["practice"][:1]
        cls.clean = perfect(cls.cases)

    def test_free_and_shift(self):
        result = score_tape(self.cases, self.clean)
        self.assertEqual(result["primitive"]["29"]["exact"], 24)
        self.assertEqual(result["conflict"]["strict"], result["conflict"]["n"])
        self.assertTrue(result["conflict"]["n"])
        self.assertEqual(result["supplied"]["BA"],
                         dict(n=12, original=12, strict=12, final=12, final_strict=12, shifted=0))
        same = {"n": 24, "strict": 24}
        clean = {k: dict(membership=same, stages=[result["primitive"][k]]) for k in self.clean}
        both = result["conflict"]["n"]
        c = dict(conflict=dict(n=both, both=both, membership=dict(strict=both)))
        refs = {family: dict(exact=n, both=n, strict=n, membership=dict(n=n, strict=n))
                for family, n in (("familiar", 36), ("omitted", 12))}
        shift = {name: {"exact": 0} for name in refs}
        expected = dict(fields=clean, selection=c, reuse={"30": dict(free=refs, shift=shift)})
        require_reference(result, expected)
        shift["omitted"]["exact"] += 1
        with self.assertRaises(ValueError):
            require_reference(result, expected)

    def test_stop_on_the_second_order(self):
        damaged = deepcopy(self.clean)
        damaged["30"][0][1][1][0][1] = 0
        result = score_tape(self.cases, damaged)
        self.assertEqual(result["supplied"]["BA"]["original"], 12)
        self.assertEqual(result["supplied"]["BA"]["strict"], 11)
        self.assertLess(result["primitive"]["30"]["strict"], 24)

    def test_invalid_address_and_missing_panel(self):
        damaged = deepcopy(self.clean)
        damaged["30"][0][0][1][0][0] = 13
        self.assertEqual(score_tape(self.cases, damaged)["supplied"]["BA"]["original"], 11)
        damaged["30"][0][0][1][0][0] = True
        with self.assertRaises(ValueError):
            score_tape(self.cases, damaged)
        with self.assertRaises(ValueError):
            score_tape(self.cases, {"26": self.clean["26"]})
        with TemporaryDirectory() as td:
            with self.assertRaises(ValueError):
                summarize(Path(td), {})
