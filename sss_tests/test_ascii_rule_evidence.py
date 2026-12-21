import unittest

from sss.suites.ascii_school.rule_evidence import FAMILY, TEST, infer, oracle, screen


class RuleTests(unittest.TestCase):
    def test_domain(self):
        rules = {tuple(oracle(r, x) for x in TEST) for r in FAMILY}
        self.assertEqual(len(rules), 48)
        for rule in FAMILY:
            sample = [(i, oracle(rule, i)) for i in range(4)]
            self.assertEqual(infer(sample, True)[0], (rule,))
            self.assertEqual(infer(sample, False)[0], (rule,))
            self.assertEqual(infer(sample + [(0, 99)], True)[0], ())
        self.assertEqual(infer([], True)[0], FAMILY)

    def test_evidence(self):
        amb, unique, bad = screen()
        self.assertEqual(
            (amb["correct"], unique["correct"], bad["correct"]), (128, 384, 0)
        )
        self.assertEqual([r["changed"] for r in (amb, unique, bad)], [0, 256, 0])
        self.assertTrue(
            all(
                r["eager"] > r["lazy"] and r["memorized"] == 0
                for r in (amb, unique, bad)
            )
        )
        self.assertEqual((bad["abstained"], bad["posterior_bits"]), (384, None))
        self.assertGreater(amb["posterior_bits"], 0)
        self.assertEqual(unique["posterior_bits"], 0)
