"""Exercise the public verifier with fictional observations and pinned source reports."""

from copy import deepcopy
import json
import unittest
from unittest.mock import patch

from sss.suites.ascii_school.reader_substeps import panels
from sss_tests.test_reader_relabel import fake
from tools.residual.reader_relabel import EDITS, measure, requests, sizes
from tools.residual.reader_relabel_verify import (
    CLOCKS, END, FORKS, SEEDS, SPLITS, check, metadata, reference, verify,
)


def fixture():
    def cells(n):
        value = dict(exact=n, strict=n, stop=n, native=[n, n], helper=[n, n],
                     edits={k: dict(both=n) for k in EDITS[1:]})
        return dict(stages=[deepcopy(value) for _ in range(4)])

    data = panels()["practice"]
    bank = {p: data[j:j+1] for j, p in enumerate(SPLITS)}
    native, scores = {}, {}
    for p in SPLITS:
        calls = requests(bank[p])
        scores[p] = measure(bank[p], fake(calls), fake(calls))
        order = {k: dict(n=n, both=n, flips=n if k == "different" else 0)
                 for k, n in sizes(bank[p])["BA"].items()}
        native[p] = dict(native=dict(cells=dict(familiar=cells(36), omitted=cells(12)), order=order))
    run = dict(design=dict(fork=24576, seed=7612, panels="a"*64), archive=dict(size=365954195),
               sha256="b"*64, rows=[dict(step=END, model="c"*64, scores=native)])
    record = dict(**metadata(run), scores=scores, timing=dict.fromkeys(CLOCKS, 1.), elapsed=6., peak=100)
    return json.loads(json.dumps(record)), run, bank


class Verification(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.example = fixture()

    def test_reader(self):
        r, original, bank = self.example
        with patch("tools.residual.reader_relabel_verify.reference", return_value=(original, bank)):
            self.assertIs(verify(r), r)

    def test_identity_and_costs(self):
        record, original, bank = self.example
        for k, bad in (("peak", True), ("elapsed", 4.), ("stack", {}), ("model", "x"),
                       ("switch", 49152), ("step", 73728.), ("sha256", ""), ("extra", [])):
            with self.subTest(k=k), self.assertRaises(ValueError):
                check(dict(record, **{k: bad}), original, bank)

    def test_changed_native_and_unexpected_items(self):
        record, original, bank = self.example
        for field in ("controls", "trace", "items", "panel"):
            r = deepcopy(record)
            x = r["scores"]["fresh"]
            if field == "controls":
                x["controls"]["AB"]["different"]["query"] = 0
            elif field == "trace":
                x["scores"]["BA"]["direct"]["first_trace"] -= 1
                x["scores"]["BA"]["to_ba"]["first_trace"] -= 1
            elif field == "items":
                x["scores"]["BA"]["global"]["replies"] = []
            else:
                r["scores"]["practice"] = x
            with self.subTest(field=field), self.assertRaises(ValueError):
                check(r, original, bank)

    def test_unsupported_reader(self):
        for pair in ((FORKS[0], 7615), (36864, SEEDS[1]), (24576., SEEDS[0])):
            with self.assertRaises(ValueError):
                reference(*pair)
