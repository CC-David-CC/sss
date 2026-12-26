import unittest

from tools.residual.structured_layout import CONDITIONS, SEEDS, classify, crossed, effects


class LayoutComparison(unittest.TestCase):
    def test_crossed_not_independent_examples(self):
        self.assertEqual(crossed([[1]*48]*3), dict(delta=144, low=144, high=144))
        self.assertEqual(crossed([[1]*48, [-1]*48, [0]*48]), dict(delta=0, low=-144, high=144))
        aligned = [[1]*24+[-1]*24]*3
        effect = crossed(aligned)
        self.assertEqual(effect["delta"], 0)
        self.assertLess(effect["low"], -30)
        self.assertGreater(effect["high"], 30)
        with self.assertRaises(ValueError):
            crossed(aligned[:2])

    def test_retention_and_fit(self):
        def run(n):
            row = dict(fit=730, transformed=730, groups_change=dict(retained=n))
            return dict(rows=[row.copy(), row.copy()])

        masks = {}
        for s in SEEDS:
            for name in CONDITIONS:
                masks[s, name+"_fixed"] = [1]*8+[0]*40
                masks[s, name+"_order"] = [0]*4+[1]*44
        result = effects(masks)["packet_on"]
        self.assertEqual(result["changes"], [dict(retained=4, gained=40, lost=4)]*3)
        pairs = [(run(8), run(44)) for _ in SEEDS]
        self.assertTrue(classify(result, pairs, True)["gain"])
        self.assertFalse(classify(result, pairs, False)["gain"])
        pairs[1][1]["rows"][0]["transformed"] = 729
        self.assertFalse(classify(result, pairs, True)["gain"])
        result["changes"][0]["retained"] += 1
        with self.assertRaises(ValueError):
            classify(result, pairs, True)
