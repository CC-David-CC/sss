"""Synthetic six-fork consistency tests and read-only historical checks."""

from copy import deepcopy
import unittest

from sss.suites.ascii_school.reader_coast import ARMS, PARAMETERS, START, contrasts, optimizer_step
from sss_tests.test_reader_coast import ROOT
from sss_tests.test_reader_signal_verify import example as signal_example
from tools.residual.reader_coast import ACTIVE, check, reference


def example():
    history, pins, _, overlaps = signal_example()
    anchor = history["arms"]["answer"]
    arms = {}
    for name in ARMS:
        arm = arms[name] = deepcopy(anchor)
        arm.update(active=ACTIVE, active_count=PARAMETERS)
        for row in arm["rows"]:
            k = row["offset"]
            if name == "frozen":
                row["model"] = anchor["rows"][0]["model"]
                d = 0.
            elif name == "decay":
                d = 1-(1-3.e-6)**k
            else:
                d = k/100.
            row.update(opt_step=optimizer_step(name, k), displacement=d, relative=d)
    report = dict(**pins, arms=arms, parent_norm=1., timing=history["timing"], elapsed=250., peak=1,
                  restart=dict(split=START+1, step=START+2, model="d"*64),
                  pairs=[dict(**item, kept=96, lost=0, gained=0) for item in contrasts()])
    return report, pins, anchor, overlaps


class VerifyCoast(unittest.TestCase):
    def test_complete(self):
        params = example()
        self.assertIs(check(*params), params[0])

    def test_anchor(self):
        for seed in (7612, 7613, 7614):
            arm = reference(ROOT, seed)
            self.assertEqual((len(arm["updates"]), len(arm["rows"])), (128, 5))

    def test_reject_drift(self):
        report, *rest = example()
        for defect in ("active", "active_count", "old_step", "reset_step", "split", "answer", "first",
                       "shrink", "frozen", "transition", "norm", "negative", "ratio", "missing",
                       "timing", "model", "native", "rng", "pair", "omitted", "new_arm"):
            r = deepcopy(report)
            arms = r["arms"]
            if defect in ("active", "active_count"):
                arms["coast"][defect] = 0
            elif defect == "old_step":
                arms["frozen"]["rows"][1]["opt_step"] += 1
            elif defect == "reset_step":
                arms["reset"]["rows"][0]["opt_step"] = START
            elif defect == "split":
                r["restart"]["step"] += 1
            elif defect == "answer":
                arms["answer"]["updates"][10]["answer"] += 1
            elif defect == "first":
                arms["coast"]["updates"][0].update(norm=0., scale=1.)
            elif defect == "shrink":
                arms["decay"]["rows"][2].update(displacement=.001, relative=.001)
            elif defect == "frozen":
                arms["frozen"]["rows"][2].update(displacement=.1, relative=.1, model="a"*64)
            elif defect == "transition":
                scores = arms["frozen"]["rows"][1]["scores"]["fresh"]
                scores["operations"]["B"]["self"]["identity_margin"] -= .1
            elif defect == "norm":
                r["parent_norm"] = float("inf")
            elif defect == "negative":
                arms["coast"]["rows"][2].update(displacement=-1., relative=-1.)
            elif defect == "ratio":
                arms["answer"]["rows"][2]["relative"] += 1.
            elif defect == "missing":
                del arms["reset"]["rows"][3]["relative"]
            elif defect == "timing":
                r["elapsed"] = 10.
            elif defect == "model":
                arms["answer"]["rows"][1]["model"] = "a"*64
            elif defect == "native":
                arms["answer"]["rows"][3]["native"]["validation"]["BB"]["trace_first"] -= 1
            elif defect == "rng":
                arms["no_first"]["rows"][4]["rng"].reverse()
            elif defect == "pair":
                r["pairs"][100]["lost"] = 1
            elif defect == "omitted":
                r["pairs"].pop()
            else:
                arms["both"] = arms["answer"]
            with self.subTest(defect=defect), self.assertRaises(ValueError):
                check(r, *rest)
