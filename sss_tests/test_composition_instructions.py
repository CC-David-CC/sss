"""A changed instruction can break a six-view group while leaving all same-order views intact."""

import unittest

from sss.records import digest
from sss.suites.ascii_school.learned.comparisons import ScoreRow
from sss.suites.ascii_school.learned.curriculum import READINGS, bank, solve_path
from sss.suites.ascii_school.learned.grading import groups, grade
from sss.suites.ascii_school.structured_teaching import PAYLOAD, STOP
from tools.residual.learned.instructions import instruction_flags, outcomes, validated_bank
from tools.residual.learned.policies import coverage, render


def fixture(binary=True):
    episodes = bank("fresh", binary=binary)[:1]
    panel = list(groups(episodes))
    events = []
    for _, group in panel:
        for t, key, (a, b), _ in group:
            u, v = solve_path(episodes[t], key, (a, b))
            events.append([[1, a//2, a%2, 0, 0, key, u, STOP, 1, 1],
                           [1, b//2, b%2, 1, 1, u, v+PAYLOAD, STOP, 1, 1]])
    return episodes, panel, events


class Instructions(unittest.TestCase):
    def test_changed_operation_is_separate(self):
        episodes, desc, events = fixture()
        gid = desc[0][0]
        for pos, keep in enumerate((False, False, True, False, True, True)):
            last = events[pos][1]
            last[7] = 0
            scores, flags, _ = grade(episodes, desc, events, "binary")
            self.assertFalse(flags[gid]["strict"])
            result = instruction_flags(episodes, flags, events, scores)
            self.assertIs(result[gid], keep)
            self.assertEqual(sum(result.values()), 47+int(keep))
            last[7] = STOP

    def test_paired_churn(self):
        episodes, desc, events = fixture(False)
        scores, flags, _ = grade(episodes, desc, events, "balanced")
        result = instruction_flags(episodes, flags, events, scores)
        a, b = [gid for gid in result if gid[2] == "BA"][:2]
        first, second = dict(result), dict(result)
        first[a] = second[b] = False
        data = outcomes(first, second, "balanced")
        self.assertEqual(data["held"]["n"], 96)
        self.assertEqual(data["familiar"]["n"], 96)
        delta = data["BA"]["change"]
        self.assertEqual((delta["retained"], delta["gained"], delta["lost"]), (10, 1, 1))
        with self.assertRaises(ValueError):
            outcomes(first, {a: True}, "balanced")

    def test_pins_and_mismatch(self):
        self.assertEqual(len(validated_bank("fresh", True)), 48)
        self.assertEqual(len(validated_bank("validation", False)), 12)
        with self.assertRaises(ValueError):
            validated_bank("confirm", True)
        episodes, desc, events = fixture()
        scores, flags, _ = grade(episodes, desc, events, "binary")
        events[1][1][4] = 0
        with self.assertRaises(ValueError):
            instruction_flags(episodes, flags, events, scores)

    def test_report_keeps_primary(self):
        episodes, desc, events = fixture()
        for i, (gid, _) in enumerate(desc):
            if gid[2] == "AA":
                events[6*i+2][1][7] = 0
        scores, flags, _ = grade(episodes, desc, events, "binary")
        raw = dict(groups=[[*gid, flags[gid]] for gid in flags], scores=scores,
                   ids=digest(list(flags)), decisions=digest(events), events=events,
                   cost=dict(calls=scores["all"]["calls"], elapsed_s=1))
        panel = ScoreRow(raw)
        source = dict(arm="binary", seed=7612, size=30451712, order="x", bank="x", parent="x")
        rows = {step: dict(intervals=[], panels=dict.fromkeys(("practice", "validation", "fresh"), panel))
                for step in READINGS}
        old = coverage(source, rows, {})
        panel.same = instruction_flags(episodes, panel.members, events, scores)
        new = coverage(source, rows, {})
        a, b = old["panels"]["fresh"], new["panels"]["fresh"]
        self.assertEqual(a["retention"], b["retention"])
        self.assertEqual(b["retention"]["AA"]["strict"]["retained"], 0)
        self.assertEqual(b["unchanged_instruction"]["AA"]["change"]["retained"], 12)
        self.assertIn("Did the same instruction", render({"7612-binary": new}))
        self.assertNotIn("Did the same instruction", render({"7612-binary": old}))
