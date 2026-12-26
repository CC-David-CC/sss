import unittest

from tools.residual.reader_erasure import ARMS, PAIRS, assess


def example(**overrides):
    groups = dict.fromkeys(ARMS, 3)
    groups.update(free=48, same=48, dual=48)
    groups.update(overrides)
    effects = {}
    for key in PAIRS:
        a, b = (groups[x] for x in key.split("-"))
        effects[key] = dict(delta=a-b, low=a-b, high=a-b, retained=min(a, b),
                            gained=max(0, a-b), lost=max(0, b-a))
    return groups, effects


class ErasureAudit(unittest.TestCase):
    def test_both_hypotheses_and_ambiguous_outcomes(self):
        self.assertEqual(assess(*example(zero=44), True),
                         dict(controls=True, eligible=True, erase=True, rewrite=False))
        self.assertTrue(assess(*example(), True)["rewrite"])
        self.assertFalse(assess(*example(mean=46), True)["rewrite"])
        self.assertFalse(assess(*example(zero=47, current=46), True)["erase"])
        self.assertFalse(assess(*example(zero=48, zero_offset=48), True)["erase"])
        self.assertFalse(assess(*example(dual_offset=44), True)["eligible"])
        self.assertFalse(assess(*example(free=43), True)["eligible"])
        self.assertFalse(assess(*example(zero=48), False)["erase"])

    def test_uncertainty_and_sham_turnover(self):
        groups, effects = example(zero=48)
        effects["zero-single"]["low"] = 0
        self.assertFalse(assess(groups, effects, True)["erase"])
        effects["sham-single"].update(retained=2, gained=1, lost=1)
        with self.assertRaises(ValueError):
            assess(groups, effects, True)
        effects.pop("sham-single")
        with self.assertRaises(ValueError):
            assess(groups, effects, True)
