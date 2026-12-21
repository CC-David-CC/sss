from collections import Counter
import unittest
from sss.suites.ascii_school.pointer_transfer import challenge, compare
from sss.suites.ascii_school.pointer_steps import walk, encoded


class ExtraDepth(unittest.TestCase):
    def test_graphs(self):
        ids = {k for k, _, _ in encoded("new", 0)}
        for k in (4, 5):
            cases = challenge(k)
            self.assertTrue(ids.isdisjoint(uid for uid, _, _ in cases))
            ids.update(uid for uid, _, _ in cases)
            self.assertEqual(len(cases), 432)
            for i in range(0, 432, 6):
                depths = []
                for uid, (tokens, mask), n in cases[i : i + 6]:
                    q = mask.index(1) - 1
                    path = walk(tokens[9:15].decode(), chr(tokens[q - 2]))
                    self.assertEqual((len(path), ord(path[-1])), (n, tokens[q + 1]))
                    depths.append(n)
                self.assertEqual(
                    Counter(depths),
                    Counter(list(range(1, k + 1)) + list(range(1, 7 - k))),
                )
        with self.assertRaises(ValueError):
            challenge(3)

    def test_cap_is_not_stop(self):
        rows = [
            dict(oracle="ABCd", passes=4, path=p, exact=True)
            for p in ("ABCD", "ABCd", "ABCe")
        ]
        r = compare(rows, True)
        self.assertEqual(
            (r["exact"], r["timeout"], r["joint"], r["path_and_answer"]), (3, 1, 2, 1)
        )
