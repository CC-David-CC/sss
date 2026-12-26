from copy import deepcopy
import unittest

from sss.suites.ascii_school.reader_chain import reference
from sss.suites.ascii_school.reader_fanout import (
    N, VIEWS, controls, execute, expected, inputs, interval, requests, routes, score,
)
from sss.suites.ascii_school.reader_relay import fresh, items


class Fanout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = items(fresh())
        cls.truth = reference(cls.bank)
        cls.cases = list(requests(cls.bank))
        cls.gold = [expected(cls.cases, cls.truth, v) for v in (False, True)]
        cls.queries = inputs(cls.cases, cls.truth)

    def test_balance_and_carriers(self):
        self.assertEqual(len(self.cases), N)
        self.assertEqual(len(VIEWS), 8)
        self.assertEqual(routes(3, 5, "overlap"), (1, 0))
        self.assertEqual(routes(3, 5, "remove_x"), (1, 1))
        self.assertEqual(routes(3, 5, "remove_y"), (0, 0))
        self.assertEqual(routes(3, 5, "permuted", 4, 6), (0, 1))
        broken = self.truth.copy()
        left = self.cases[0][0][0]
        broken[self.cases[0][1][0]] = broken[left]
        with self.assertRaises(ValueError):
            expected(self.cases, broken, True)
        with self.assertRaises(ValueError):
            routes(0, 1, "fake")

    def test_removal(self):
        self.assertEqual(controls(self.cases, self.bank, self.gold)["solver"]["strict"], N)
        for wire in ("remove_x", "remove_y", "independent", "overlap"):
            out, counts = execute(self.queries, self.truth, wire)
            self.assertEqual(counts["issued"], N*8)
            f = score(out, self.gold[1])
            self.assertEqual(f["upstream"], N)
            self.assertEqual(f["strict"], N if wire == "overlap" else 0)
            self.assertEqual(f["complete"], N if wire == "overlap" else
                             N//4 if wire == "independent" else N//2)
        self.assertEqual(f["edits"]["recode_y"][0]["both"], N)

    def test_permutation_and_missing(self):
        for i in range(8):
            for j in (2, 3):
                self.assertEqual(sorted(group[i][j] for group in self.queries),
                                 sorted(group[i][j+2] for group in self.queries))
        subset = deepcopy(self.queries[:1])
        group = list(subset[0])
        group[0] = (*group[0][:4], None, 1)
        out, counts = execute([group], self.truth, "permuted")
        self.assertEqual(counts["issued"], 7)
        self.assertEqual(score(out, self.gold[1][:1])["edits"]["order_x"][0]["invalid"], 1)
        self.assertEqual(interval([576]*12, [0]*12), dict(delta=N, low=N, high=N))
        with self.assertRaises(ValueError):
            interval([576]*11, [0]*12)
