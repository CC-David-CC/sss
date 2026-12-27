"""Paired display checks using synthetic counts only."""

import unittest

from sss.suites.ascii_school.learned.curriculum import COMMON, READINGS
from tools.residual.learned.order_matrix import ARMS, FOUR, N, PANELS, STEPS, changes, render


def equal(n):
    return dict(retained=n, lost=0, gained=0, neither=N-n)


def fixture():
    settings = dict(source_digest="d"*64,
                    seeds={"7612": dict(initial_model="e"*64,
                                        requests_by_arm=dict(concentrated="c"*64, balanced="b"*64))})
    parents = [dict(schedule="p4_fields", step=49152, seed=7612, checkpoint="a"*64)]
    comparisons = {}
    for panel in PANELS:
        paired = {}
        for k in (*COMMON, "common"):
            m = len(COMMON) if k == "common" else 1
            paired[k] = dict(left=50*m, right=62*m, n=N*m, retained=42*m, lost=8*m,
                             gained=20*m, neither=(N-70)*m, per_table=[[m, 12*m] for _ in range(12)],
                             delta=dict(tables=12, numerator=12*m, mean=1/12, interval=[1/12, 1/12]))
        comparisons[panel] = dict(matched=paired, macro=1/12)
    scores = dict(runs={}, paired={"7612": comparisons})
    actions = dict(version="four-action-pairs-v1", runs={})
    for arm, n in zip(ARMS, (50, 62), strict=True):
        key = "7612-"+arm
        run = dict(seed=7612, arm=arm, parent="a"*64, bank="9"*64, panels={},
                   reader_parameters=30451712, controller_parameters=24648,
                   matched_order=settings["seeds"]["7612"]["requests_by_arm"][arm],
                   models={str(i): dict(model="e"*64, code="d"*64) for i in READINGS},
                   cost=dict(updates=12288, presentations=98304),
                   fingerprints={s: {p: dict(ids=p) for p in PANELS} for s in STEPS})
        actions["runs"][key] = {}
        for panel in PANELS:
            strict = {k: dict(n=N, strict=equal(n), original=equal(96)) for k in FOUR}
            strict["all"] = dict(strict=dict(retained=16*n))
            fixed = {k: dict(n=N, before=80, after=80, change=equal(80)) for k in FOUR}
            readings = {s: {k: dict(groups=N, strict=n, original=96, endpoint=102) for k in FOUR}
                        for s in STEPS}
            run["panels"][panel] = dict(retention=strict, counts=readings, unchanged_instruction=fixed)
            views = {}
            for k in FOUR:
                alt = "BB" if k == "AA" else "AA"
                views[k] = dict(original=dict(executed={k: 96, alt: 20, "incomplete": 28},
                                              correct_endpoint={k: 96, alt: 6}, correct_path={k: 96}))
            actions["runs"][key]["12288/"+panel] = dict(views=views)
        scores["runs"][key] = run
    return scores, actions, settings, parents


class OrderMatrix(unittest.TestCase):
    def setUp(self):
        self.args = fixture()
        self.left = self.args[0]["runs"]["7612-concentrated"]
        self.delta = self.args[0]["paired"]["7612"]["fresh"]

    def test_two_full_matrices_per_panel(self):
        text = render(*self.args)
        self.assertEqual(text.count("50 / 80 / 96"), 32)
        self.assertEqual(text.count("62 / 80 / 96"), 32)
        self.assertEqual(text.count("★"), 32)
        self.assertEqual(text.count("| BA | 50/144 | 62/144 | 8 | 20 | +8.33 |"), 2)
        self.assertIn("| common | 250/720 | 310/720 | 40 | 100 |", text)
        self.assertIn("| BA | concentrated | AA × 20, BA × 96, incomplete × 28 | 102 |", text)

    def test_equal_totals_allow_different_ids(self):
        self.assertEqual(changes(dict(retained=0, lost=51, gained=51, neither=474), 51, 51, 576), 0)

    def test_unmatched_history(self):
        self.left["parent"] = "f"*64
        with self.assertRaisesRegex(ValueError, "Different treatment"):
            render(*self.args)

    def test_mixed_splits(self):
        self.left["fingerprints"]["9216"]["fresh"]["ids"] = "validation"
        with self.assertRaisesRegex(ValueError, "Different request"):
            render(*self.args)

    def test_non_nested(self):
        fixed = self.left["panels"]["fresh"]["unchanged_instruction"]["BA"]
        fixed.update(before=40, after=40, change=equal(40))
        with self.assertRaisesRegex(ValueError, "Non-nested"):
            render(*self.args)

    def test_missing_actions_and_arbitrary_labels(self):
        rows = self.args[1]["runs"]["7612-concentrated"]["12288/fresh"]["views"]
        rows["BA"]["original"]["executed"] = {"AB": 1, "| unrelated |": 143}
        with self.assertRaisesRegex(ValueError, "Invalid action"):
            render(*self.args)

    def test_unmatched_final_score(self):
        rows = self.args[1]["runs"]["7612-concentrated"]["12288/fresh"]["views"]
        rows["BD"]["original"]["correct_endpoint"]["AA"] = 4
        with self.assertRaisesRegex(ValueError, "Different action outcomes"):
            render(*self.args)

    def test_conflicting_delta(self):
        self.delta["matched"]["CB"]["per_table"][1][0] = 0
        with self.assertRaisesRegex(ValueError, "Table contrast"):
            render(*self.args)

    def test_incomplete(self):
        self.left["models"].pop("3072")
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            render(*self.args)

    def test_changed_macro(self):
        self.delta["macro"] = .3
        with self.assertRaisesRegex(ValueError, "Macro"):
            render(*self.args)


if __name__ == "__main__":
    unittest.main()
