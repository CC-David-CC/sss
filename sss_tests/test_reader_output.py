"""Check crossed output accounting without observing a crossed model."""

from copy import deepcopy
from functools import lru_cache
import unittest

from sss.suites.ascii_school.reader_compose import KEYS, Request
from sss.suites.ascii_school.reader_output import ARMS, CELLS, PLAN, SPLITS, references
from sss.suites.ascii_school.reader_substeps import SEEDS, panels
from sss.suites.ascii_school.structured_teaching import PAYLOAD
from tools.residual.reader_output import ROOT, verify


@lru_cache
def populations():
    data = panels()
    return {(s, op): sum(Request(table, k, (i,)).answer()-PAYLOAD == k
                         for table, _ in data[s] for k in KEYS)
            for s in SPLITS for i, op in enumerate("AB")}


def sham(seed):
    """Repeat each diagonal unchanged, substituting only a synthetic digest."""
    sources, frozen = references(ROOT, seed)
    cfg = sources["P"]["design"]
    pins, cells = {}, {}
    for i, (letter, source) in enumerate(sources.items()):
        row = source["rows"][-1]
        pins[letter] = dict(step=row["step"], checkpoint=source["sha256"], model=row["model"],
                            readout=str(i)*64)
    for name in CELLS:
        body, output = name
        scores = deepcopy(frozen[body]["scores"])
        for split, p in scores.items():
            for op, r in p["operations"].items():
                r.pop("row")
                r.pop("wrong")
                r["identity"] = populations()[split, op]
                r["value"].update(in_range=576, row=576)
            for program in p["programs"].values():
                program.pop("changes")
                program["joint"] = program["joint"]["self"]
                program["arms"] = {k: program["arms"][k] for k in ARMS}
                for arm in program["arms"].values():
                    arm.pop("follows_swap")
                    if body != output:
                        arm["change"] = {
                            "original": dict(kept=arm["both"], gained=0, lost=0),
                            "strict": dict(kept=arm["path_strict"], gained=0, lost=0)}
        cells[name] = dict(body=pins[body]["model"], readout=pins[output]["readout"], seconds=1.,
                           scores=scores)
    return dict(plan=PLAN, seed=seed, panels=cfg["panels"], torch=cfg["torch"], parameters=cfg["parameters"],
                sources=pins, cells=cells, setup_s=1., restore_s=1., verify_s=1., elapsed=8., peak=1)


class Output(unittest.TestCase):
    def test_shams(self):
        for seed in SEEDS:
            r = sham(seed)
            self.assertIs(verify(r), r)

    def test_mispaired_or_modified(self):
        baseline = sham(SEEDS[0])
        for case in ("row", "source", "wrong_body", "readout", "change", "wrong_panel",
                     "clock", "extra", "missing", "diagonal"):
            data = deepcopy(baseline)
            cell = data["cells"]["CP"]
            panel = cell["scores"]["validation"]
            if case == "row":
                panel["operations"]["A"]["value"]["row"] -= 1
            if case == "source":
                data["sources"]["P"]["model"] = data["sources"]["C"]["model"]
            if case == "wrong_body":
                cell["body"] = data["sources"]["P"]["model"]
            if case == "readout":
                cell["readout"] = data["sources"]["C"]["readout"]
            if case == "change":
                panel["programs"]["AA"]["arms"]["true"]["change"]["strict"]["lost"] += 1
            if case == "wrong_panel":
                panel["operations"]["A"]["identity"] += 1
            if case == "clock":
                data["elapsed"] = 721
            if case == "extra":
                data["cells"]["PP"]["masks"] = []
            if case == "missing":
                del data["cells"]["PC"]
            if case == "diagonal":
                data["cells"]["CC"]["scores"]["fresh"]["operations"]["B"]["self"]["type_margin"] += .1
            with self.subTest(case=case), self.assertRaises(ValueError):
                verify(data)
