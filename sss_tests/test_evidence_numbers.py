import unittest

from sss.suites.ascii_school.evidence_numbers import panels, solve, VIEWS


class Evidence(unittest.TestCase):
    def test_counterfactuals_and_positions(self):
        practice, dev = panels()
        self.assertEqual(len(practice), 768)
        self.assertEqual(len(dev), 48*len(VIEWS))
        self.assertEqual([sum(e["support"] == i for e in practice) for i in range(4)], [192]*4)
        for i in range(0, len(dev), 5):
            items = dev[i:i+5]
            self.assertEqual([e["answer"] == items[0]["answer"] for e in items],
                             [True, False, False, True, True])
            for e in items:
                self.assertEqual(len(set(solve(f) for _, f in e["rows"])), 4)
                self.assertEqual(solve(dict(e["rows"])[e["owner"]]), e["answer"])
                self.assertEqual(e["rows"][e["support"]][0], e["owner"])

    def test_solvers(self):
        self.assertEqual(solve("has 2 balls gets 4 more".split()), 6)
        self.assertEqual(solve("has 6 balls gives 3 away".split()), 3)
        self.assertEqual(solve("blue red blue green green red".split()), 2)
