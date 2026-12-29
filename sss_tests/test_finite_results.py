"""Keep the finite census tied to the registered training histories."""

import unittest

from sss_tests.test_key_results import example
from tools.residual.learned import finite_results as f


def census(histories):
    models = {}
    for name, row in histories.items():
        panels = {}
        for step in map(str, f.ENDS):
            scores = dict(real=11088, practice=384, other=10704, denied=11088, shifted=11088)
            classes = [dict(correct=2772, min_abs_gap=1.0, gap_range=2.0, min_true_gap=-1.0) for _ in range(4)]
            panels[step] = dict(model=row["points"][step]["model"], correct=scores, classes=classes)
        models[name] = panels
    return dict(protocol="sss.finite-key.v1", size=22176, practice=768, models=models)


class FiniteJoin(unittest.TestCase):
    def test_both_endpoints(self):
        histories = example()
        text = f.render(census(histories), histories)
        self.assertEqual(text.count("| 821"), 48)
        self.assertIn("22,176", text)
        self.assertIn("10,080", text)

    def test_missing_invalid_or_mismatched(self):
        histories = example()
        for case in ("missing", "checkpoint", "denied", "class", "nonfinite", "sign", "total", "practice"):
            data = census(histories)
            panel = data["models"]["8213-flat-fade"]["12288"]
            if case == "missing":
                del data["models"]["8214-aligned-always"]
            elif case == "checkpoint":
                panel["model"] = "e"*64
            elif case == "denied":
                panel["correct"]["denied"] += 1
            elif case == "class":
                panel["classes"][3]["correct"] += 2
            elif case == "nonfinite":
                panel["classes"][1]["min_abs_gap"] = float("inf")
            elif case == "sign":
                panel["classes"][1]["min_true_gap"] = 1.0
            elif case == "total":
                panel["correct"]["other"] -= 1
            elif case == "practice":
                panel["correct"]["practice"] += 1
                panel["correct"]["other"] -= 1
            with self.subTest(case=case), self.assertRaises(ValueError):
                f.check(data, histories)
