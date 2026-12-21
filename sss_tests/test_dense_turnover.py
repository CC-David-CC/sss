import unittest

from tools.residual.dense_turnover import equality_rows, survival, transitions


class Turnover(unittest.TestCase):
    def test_same_net(self):
        data = transitions(set("abcd"), [set("ab"), set("ac"), set("ab")])
        self.assertEqual(
            data,
            {
                "items": 4,
                "always": 1,
                "never": 1,
                "variable": 2,
                "gained": 2,
                "lost": 2,
                "net": 0,
            },
        )
        with self.assertRaises(ValueError):
            transitions(set("a"), [set(), set("b")])
        with self.assertRaises(ValueError):
            transitions(set("a"), [set()])

    def test_equal_swaps(self):
        labels = {i: "yes" if i < 16 else "no" for i in range(32)}
        history = [set(range(16))] + [set(range(16, 32))] * 64
        rows = list(equality_rows(4201, 1024, labels, history))
        self.assertEqual((rows[0]["round"], rows[-1]["round"]), (961, 1024))
        self.assertEqual(
            (rows[0]["yes_loss"], rows[0]["no_gain"], rows[1]["no_gain"]), (16, 16, 0)
        )
        with self.assertRaises(ValueError):
            list(equality_rows(4201, 1024, labels | {0: "unknown"}, history))

    def test_survival(self):
        hits = [set()] + [{1}] * 31 + [{1, 2}] + [{2}] + [{1, 2}] * 31
        r = survival({1, 2}, hits)
        self.assertEqual((r["gain"], r["gain_at_32"], r["gain_through_32"]), (2, 1, 1))
        self.assertEqual(r["loss"], 0)
        hits[4] = set()
        r = survival({1, 2}, hits)
        self.assertEqual((r["gain"], r["gain_at_8"], r["gain_through_8"]), (3, 3, 2))
        self.assertEqual((r["loss"], r["loss_at_1"]), (1, 0))
        with self.assertRaises(ValueError):
            survival({1, 2}, hits[:-1])

    def test_archive_coverage(self):
        from tools.residual.dense_turnover import source_end

        self.assertEqual(source_end(2112, None), 2112)
        self.assertEqual(source_end(2112, 2304), 2304)
        for n in (2048, 2305, False, 2304.0):
            with self.assertRaises(ValueError):
                source_end(2112, n)
