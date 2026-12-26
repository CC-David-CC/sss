import unittest

from sss.suites.ascii_school.reader_coordination import allocations, cases, panels, policies, pooled


class Coordination(unittest.TestCase):
    def test_complete_sets_and_coherent_selection(self):
        score = ([0]*8+[7]*4+[1]*4+[0]*8+[3]*4+[4]*4)*3
        request = [(i//8) % 2 for i in range(len(score))]
        choices = policies(score, request)
        for name, mask in choices.items():
            self.assertEqual(sum(mask), 24, name)
            for group in allocations(len(score)):
                self.assertEqual(sum(mask[i] for i in group), 1, name)
            if name in ("bundle", "order", "request", "opposite", "random_table", "wrong"):
                self.assertEqual(mask, [mask[i ^ 4] for i in range(len(score))])
        self.assertEqual(choices["bundle"], ([0]*8+[1]*8+[0]*16)*3)
        self.assertEqual(choices["local"], ([0]*8+[1]*4+[0]*16+[1]*4)*3)
        self.assertEqual(choices["local"], choices["false"])
        self.assertEqual(choices["wrong"], choices["bundle"])
        self.assertEqual(choices["relation"], choices["request"])
        self.assertEqual(choices["opposite"], ([0]*24+[1]*8)*3)
        self.assertEqual(choices["random"], policies(score, request)["random"])
        self.assertTrue(all(not bit or request[i] for i, bit in enumerate(choices["random_table"])))

    def test_order_grouping_is_partial(self):
        rank = [0]*32
        rank[0], rank[17] = 6, 8
        self.assertEqual(pooled(rank, 2)[4], 3)
        self.assertEqual(pooled(rank, 8)[7], .75)
        result = policies(rank, [0]*32)
        self.assertTrue(result["order"][0] and result["order"][17])
        self.assertFalse(result["bundle"][0])
        self.assertEqual(sum(result["bundle"][16:24]), 8)

    def test_invalid_inputs(self):
        for scores in ([], [1]*31, [float("nan")]*32):
            with self.assertRaises(ValueError):
                policies(scores, scores)
        with self.assertRaises(ValueError):
            pooled([0]*32, 3)
        with self.assertRaises(ValueError):
            cases([])
        with self.assertRaises(ValueError):
            panels(b"")
