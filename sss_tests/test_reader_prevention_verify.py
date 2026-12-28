"""Test complete fiction and detect changed windows, histories, comparisons or references."""

from copy import deepcopy
import unittest

from sss.suites.ascii_school.reader_prevention import (
    ARMS, OFFSETS, applied, contrasts, history_grid, lag_contrasts,
)
from sss_tests.test_reader_signal_verify import example as signal_example
from tools.residual.reader_prevention import N, START, changes, check


def example():
    past, pins, _, overlaps = signal_example()
    anchor = past["arms"]["answer"]
    rows = []
    for k in OFFSETS:
        base = next((r for r in anchor["rows"] if r["offset"] == k), anchor["rows"][1])
        rows.append(dict(deepcopy(base), step=START+k, offset=k, model=f"{k:064x}", train_s=k/10))
    arms = {}
    for name in ARMS:
        updates = [dict(r, applied=applied(name, i), field=1. if i <= 32 else None)
                   for i, r in enumerate(anchor["updates"], 1)]
        arms[name] = dict(restore_s=1., updates=updates, rows=deepcopy(rows),
                          prefix_models=[f"{k:064x}" for k in range(1, 17)])
    report = dict(**pins, restart=dict(split=START+1, step=START+2, model=f"{2:064x}"),
                  anchor_changes=[changes(deepcopy(r["scores"])) for r in anchor["rows"][1:]],
                  arms=arms, pairs=[dict(**q, kept=N, lost=0, gained=0) for q in contrasts()],
                  lag_pairs=[dict(**q, kept=N, lost=0, gained=0) for q in lag_contrasts()],
                  histories=[dict(**q, counts=[0]*255+[N]) for q in history_grid()],
                  timing=past["timing"], elapsed=250., peak=1)
    return report, pins, anchor, overlaps


class VerifyPrevention(unittest.TestCase):
    def test_complete(self):
        params = example()
        self.assertIs(check(*params), params[0])

    def test_timeline_schema(self):
        from tools.residual.reader_prevention_timeline import SEEDS, SIZES, tables
        r = check(*example())
        outputs = tables({s: dict(r, seed=s) for s in SEEDS})
        self.assertEqual({k: len(rows) for k, rows in outputs.items()}, SIZES)
        self.assertTrue(all(row["ties"] == 6 for row in outputs["signs"]))
        self.assertTrue(all(row["protected"] == N for row in outputs["history"]))

    def test_reject_drift(self):
        report, *rest = example()
        for defect in ("early", "late", "withdraw", "window", "norm", "delayed", "first", "answer",
                       "anchor", "shift", "loss", "step", "restart", "repeat", "hist", "bin",
                       "lag", "pair", "clock", "native"):
            r = deepcopy(report)
            arms = r["arms"]
            if defect in ("early", "late"):
                arms[defect]["updates"][16]["applied"] = defect == "early"
            elif defect == "withdraw":
                arms["swap_late"]["updates"][32]["field"] = 0.
            elif defect == "window":
                arms["swap_early"]["updates"][31]["field"] = None
            elif defect == "norm":
                arms["early"]["updates"][0]["norm"] = float("nan")
            elif defect == "delayed":
                arms["late"]["prefix_models"][4] = "d"*64
            elif defect == "first":
                arms["swap_late"]["updates"][0]["field"] += 1
            elif defect == "answer":
                arms["sham"]["updates"][127]["answer"] += 1
            elif defect == "anchor":
                r["anchor_changes"].pop()
            elif defect == "shift":
                arms["late"]["updates"][0]["field"] += 1
            elif defect == "loss":
                arms["swap_early"]["updates"][20]["field"] = -1
            elif defect == "step":
                arms["early"]["rows"][3]["step"] = 16
            elif defect == "restart":
                r["restart"]["model"] = "a"*64
            elif defect == "repeat":
                r["histories"][1] = r["histories"][0]
            elif defect == "hist":
                r["histories"][-1]["counts"][-2:] = [1, N-1]
            elif defect == "bin":
                r["histories"][2]["counts"][0] = True
            elif defect == "lag":
                r["lag_pairs"][7]["after_offset"] += 1
            elif defect == "pair":
                r["pairs"][-1]["lost"] = 1
            elif defect == "clock":
                r["elapsed"] = 1.
            else:
                arms["sham"]["rows"][-1]["native"]["fresh"]["AA"]["trace_second"] -= 1
            with self.subTest(defect=defect), self.assertRaises(ValueError):
                check(r, *rest)
