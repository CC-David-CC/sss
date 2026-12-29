"""Synthetic REHEARSE histories with no training or evaluation inputs."""

from copy import deepcopy
import unittest

from sss_tests.test_reader_prevention_verify import example as short
from tools.residual.reader_rehearse import (
    ASSISTED, ARMS, EDITS, FAMILIAR, N, OFFSETS, SPLITS, START, WITHDRAW, check, interval,
)
from tools.residual.reader_rehearse_join import SIZE, binding, combine, unpack


def example():
    old, pins = short()[:2]
    pins["switch"] = {str(t): f"{t:064x}" for t in range(3072, WITHDRAW+1, 3072)}
    arms, grids = {}, {}
    for wave, name in enumerate(ARMS):
        ref = old["arms"]["sham"]
        readings, chunks = [], []
        previous = 0
        snapshots = []
        prefix = [dict(r, applied=name != "sham") for r in ref["updates"][:16]]
        for t in OFFSETS:
            source = next((r for r in ref["rows"] if r["offset"] == t), ref["rows"][1])
            row = dict(deepcopy(source), step=START+t, offset=t, model=f"{t:064x}", train_s=t/10,
                       fit=dict.fromkeys(FAMILIAR, N), assisted={})
            for panel in SPLITS:
                items = row["native"][panel]
                items["BA"] = items["AA"].copy()
                for r in items.values():
                    edits = {k: dict(both=N, flips=0 if k in ("order", "alternative") else N)
                             for k in EDITS}
                    r.update(strict=N, edits=edits)
                if t in ASSISTED:
                    assisted = dict(exact=N, strict=N, first=N, second=N, both_rows=N,
                                    rows_and_exact=N, edits=deepcopy(edits),
                                    paired={m: dict(kept=N, lost=0, gained=0) for m in ("exact", "strict")})
                    row["assisted"][panel] = dict(direct_rows_and_exact=N, to_ab=assisted)
            if t in ASSISTED:
                snapshots.append(dict(offset=t, model=row["model"], sha256=f"{t+wave:064x}",
                                      size=365954195, seconds=1.))
            readings.append(row)
            if t:
                event = dict(ref["updates"][0], field=1. if t <= WITHDRAW else None,
                             applied=name != "sham" and t <= WITHDRAW)
                chunks.append(interval([event]*(t-previous), previous, t, name))
            previous = t
        arms[name] = dict(rows=readings, intervals=chunks, wave=wave, prefix=prefix, snapshots=snapshots,
                          prefix_models=ref["prefix_models"].copy(), restart=old["restart"].copy(),
                          timing=old["timing"], elapsed=6000., peak=1)
        raw = bytes([1])*SIZE
        grids[name] = unpack(pins, name, raw, binding(pins, name, raw))
    return dict(**pins, arms=arms, **combine(grids), controls={}), pins, old, {}


class Verifier(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.args = example()

    def test_complete(self):
        self.assertIs(check(*self.args), self.args[0])

    def test_reject_bad_assistance_or_saved_state(self):
        for issue in ("cut", "seal", "model", "sham", "insert", "edit", "gain", "loc", "direct", "strict"):
            r = deepcopy(self.args[0])
            arm = r["arms"]["swap"]
            score = arm["rows"][-1]["assisted"]["fresh"]
            ab = score["to_ab"]
            if issue == "cut":
                arm["snapshots"].pop(0)
            elif issue == "seal":
                arm["snapshots"][-1]["sha256"] = "bad"
            elif issue == "model":
                arm["snapshots"][0]["model"] = "f"*64
            elif issue == "sham":
                r["arms"]["sham"]["rows"][7]["model"] = "a"*64
            elif issue == "insert":
                arm["rows"][0]["assisted"] = arm["rows"][-1]["assisted"]
            elif issue == "edit":
                ab["edits"]["alternative"]["flips"] = 1
            elif issue == "gain":
                ab["paired"]["strict"]["gained"] = 1
            elif issue == "loc":
                ab["first"] -= 1
            elif issue == "direct":
                score["direct_rows_and_exact"] -= 1
            else:
                ab["strict"] = 1
            with self.subTest(issue=issue), self.assertRaises(ValueError):
                check(r, *self.args[1:])

    def test_reject_edits(self):
        for issue in ("replay", "release", "wave", "anchor", "restart", "clock", "interval",
                      "native", "history", "joint", "cohistory", "pairs", "extra", "practice"):
            r = deepcopy(self.args[0])
            arm = r["arms"]["target"]
            if issue == "replay":
                arm["prefix_models"][7] = "a"*64
            elif issue == "release":
                arm["intervals"][15]["applied"] = 1
            elif issue == "wave":
                arm["wave"] = 0
            elif issue == "anchor":
                arm["rows"][0]["native"]["fresh"]["AB"]["trace_second"] -= 1
            elif issue == "restart":
                arm["restart"]["step"] += 1
            elif issue == "clock":
                arm["elapsed"] = 1.
            elif issue == "interval":
                arm["intervals"][0]["digest"] = "c"*64
            elif issue == "native":
                arm["rows"][-1]["native"]["fresh"]["BA"]["edits"]["first"]["both"] = 0
            elif issue == "history":
                r["histories"][0]["counts"] = [[1, 95], [1, 1]]
            elif issue == "joint":
                r["joint"][-1]["kept"] = 0
            elif issue == "cohistory":
                r["cohistories"][1]["counts"] = [[0, 96]]
            elif issue == "pairs":
                r["pairs"][1]["lost"] = 1
            elif issue == "practice":
                arm["rows"][1]["fit"]["BA"] = 0
            else:
                arm["bits"] = []
            with self.subTest(issue=issue), self.assertRaises(ValueError):
                check(r, *self.args[1:])
