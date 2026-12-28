"""The frozen-key gates count stopped paths and matched changes separately."""

from copy import deepcopy
import unittest

from tools.residual.reader_key_verify import ARMS, PANELS, PROGRAMS, N, across
from tools.residual.reader_key_tables import advantage, check_retention, decisions


def state(before):
    bit = int(before)
    mask = [bit]+[0]*(N-2)+[1-bit]
    score = dict(both=1, path_strict=1)
    arms = {k: score for k in ARMS}
    item = dict(step=49152 if before else 52224, seed=7612, panels="same",
                plan="same", checkpoint="initial" if before else "later",
                parent="previous" if before else "initial", torch="same",
                scores={s: dict(programs={p: dict(arms=arms) for p in PROGRAMS}) for s in PANELS})
    groups = {k: dict(original=mask, strict=mask) for k in ARMS}
    return dict(report=item, private_masks={s: {p: groups for p in PROGRAMS} for s in PANELS})


class FrozenKeyTables(unittest.TestCase):
    def test_strict_advantage_over_each_control(self):
        a = dict(self_keys=dict(both=4, path_strict=3), self_full=dict(both=2, path_strict=1),
                 value=dict(both=3, path_strict=1), toggled=dict(both=2, path_strict=2))
        self.assertEqual(advantage(a), dict(original_delta=1, strict_delta=1, useful=True))
        for name in ("self_full", "value", "toggled"):
            for field in ("both", "path_strict"):
                changed = deepcopy(a)
                changed[name][field] = a["self_keys"][field]
                self.assertFalse(advantage(changed)["useful"])

    def test_row_must_beat_both(self):
        op = dict(self=dict(keys=dict(exact=51), beats_symbol=True, beats_stopped=False),
                  row=dict(keys=dict(exact=52)), wrong=dict(keys=dict(exact=52)))
        b = deepcopy(op)
        b["wrong"]["keys"]["exact"] = 51
        left, right = decisions(dict(operations=dict(A=op, B=b)))
        self.assertFalse(left["row_improves"])
        self.assertEqual(right, dict(operation="B", symbol=True, stopped=False, row_improves=True))

    def test_join_and_recheck_all_cells(self):
        first, last = state(True), state(False)
        grid = {(49152, 7612): first["report"], (52224, 7612): last["report"]}
        rows = list(across(first, last))
        self.assertEqual(len(rows), 160)
        check_retention(rows, grid)
        self.assertTrue(all((r["kept"], r["lost"], r["gained"]) == (0, 1, 1) for r in rows))
        for key, bad in (("event", "wrong"), ("arm", "wrong"), ("after", 2),
                         ("gained", 0), ("kept", 1), ("extra", 0)):
            with self.assertRaises(ValueError):
                check_retention([dict(rows[0], **{key: bad}), *rows[1:]], grid)
        with self.assertRaises(ValueError):
            check_retention(rows[:-1], grid)
        with self.assertRaises(ValueError):
            check_retention(rows+rows[-1:], grid)

    def test_wrong_history(self):
        for field in ("seed", "panels", "plan", "parent", "torch", "step"):
            b = state(False)
            b["report"][field] = "different"
            with self.assertRaises(ValueError):
                list(across(state(True), b))
