"""Synthetic consistency tests for eight probes. No trained outputs."""

from copy import deepcopy
import unittest
from unittest.mock import patch

from tools.residual.reader_switch_early import (
    ARMS, EDITS, EVENTS, N, OFFSETS, PLAN, PROGRAMS, SPLITS, START, SUBSET, check_prefix, verify,
)


def caller(success, first):
    k = N if success else 0
    common = dict(families=N, complete=k, constant=0, total=6*N, exact=6*k, distinct=12,
                  most_common=N//2, relevant=dict(pairs=3*N, both=3*k, flips=3*N),
                  nuisance=dict(pairs=2*N, both=2*k, flips=0))
    edits = {}
    for name in EDITS:
        flips = N if name in ("first", "second", "key") else 0
        edits[name] = dict(flips=flips, accepted=N, accepted_flips=flips, both=k, path_both=k)
    row = dict(n=N, valid=N, first=k, both=k, final_only=0, exact=k, stop=N,
               strict=k, path_strict=k, edits=edits, common=common)
    if not first:
        row["change"] = {label: dict(kept=k, lost=0, gained=0) for label in EVENTS}
    return row


def panel(split, first):
    n = 84 if split == "validation" else 87
    good = dict(correct=N, in_range=N, exact=N, stop=N)
    key = dict(n=N, fixed=8, row=N, key_ties=0, type_ties=0, shifted=0, shifted_stopped=0,
               identity_margin=1., type_margin=1., full=good.copy(), keys=good.copy(),
               beats_symbol=True, beats_stopped=True,
               conflict=dict(n=n, full=dict(key=n, destination=0), keys=dict(key=n, destination=0)))
    operations = {name: dict(identity=hits, self=deepcopy(key),
                             value=dict(symbol=N, exact=N, stop=N, row=N, in_range=N))
                  for name, hits in zip(("A", "B"), (4, 10) if split == "validation" else (9, 9))}
    programs = {p: dict(joint=[0]*15+[N],
                        arms={m: caller(m not in ("toggled", "swap"), first) for m in ARMS})
                for p in PROGRAMS}
    return dict(operations=operations, programs=programs)


def fixture():
    rows = [dict(offset=o, step=START+o, model=f"{o:064x}", train_s=float(o)/10, probe_s=1.,
                 scores={p: panel(p, not o) for p in SPLITS}) for o in OFFSETS]
    timing = dict(setup=1., restore=1., boundary=3., split=1., extra=8.,
                  training=rows[-1]["train_s"], final=3., verify=1.)
    report = dict(parent="before", child="after", start=START, subset=SUBSET, plan=PLAN, seed=7612,
                  order="fixed", panels="fixture", restart={}, peak=1024, elapsed=330., rows=rows,
                  timing=timing)
    cfg = {k: report[k] for k in ("seed", "order", "panels", "restart", "parent")}
    return report, dict(sha256="before", rows=rows[:1]), dict(sha256="after", rows=rows[-1:], design=cfg)


class VerifySwitch(unittest.TestCase):
    def test_frozen_endpoint_prefix(self):
        report, before, after = fixture()
        row = verify(report, before, after)["rows"][0]
        frozen = dict(step=row["step"], model=row["model"])
        masks = {split: {name: {mode: {event: [int(mode not in ("toggled", "swap"))]*N
                                         + [0]*(576-N) for event in EVENTS}
                                 for mode in ARMS} for name in PROGRAMS} for split in SPLITS}
        replay = dict(report=frozen, private_masks=masks)
        with patch("tools.residual.reader_switch_early.verify_key", return_value=frozen) as check:
            self.assertEqual(check_prefix(row, before, replay), 96)
            check.assert_called_once_with(frozen, before, masks)
            with self.assertRaises(ValueError):
                check_prefix(dict(row, step=row["step"]+1), before, replay)
            # Keep the full-panel count, move one success outside the first eight tables.
            bits = masks["fresh"]["BA"]["self_keys"]["strict"]
            bits[N-1], bits[N] = 0, 1
            with self.assertRaisesRegex(ValueError, "fresh BA self_keys strict"):
                check_prefix(row, before, replay)

    def test_complete(self):
        report, before, after = fixture()
        self.assertIs(verify(report, before, after), report)
        for changed in (dict(rows=report["rows"][:-1]), dict(order="other"), dict(parent="other"),
                        dict(elapsed=1801.), dict(subset="other"), dict(plan="other"), dict(inputs=[])):
            with self.assertRaises(ValueError):
                verify(dict(report, **changed), before, after)

    def test_bound_to_order_and_transitions(self):
        for what in ("clock", "edit", "membership", "key", "identity", "joint", "control", "extra"):
            report, before, after = fixture()
            row = report["rows"][3]
            p = row["scores"]["fresh"]
            a = p["programs"]["BA"]["arms"]["self_keys"]
            if what == "clock":
                row["offset"] += 1
            if what == "edit":
                a["edits"]["order"]["path_both"] -= 1
            if what == "membership":
                a["change"]["strict"]["gained"] += 1
            if what == "key":
                p["operations"]["B"]["self"]["keys"]["stop"] -= 1
            if what == "identity":
                p["operations"]["A"]["identity"] -= 1
            if what == "joint":
                h = p["programs"]["BA"]["joint"]
                h[14], h[15] = 1, N-1
            if what == "control":
                p["operations"]["B"]["self"]["beats_symbol"] = False
            if what == "extra":
                a["groups"] = []
            with self.subTest(what=what), self.assertRaises(ValueError):
                verify(report, before, after)
