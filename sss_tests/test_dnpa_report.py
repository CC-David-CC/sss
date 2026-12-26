import unittest

from sss.suites.ascii_school.dnpa_report import (
    ARMS, SEEDS, STEPS, contrast, public_rows, retained, validate,
)


def fixture(seed, name):
    selector, arm = name.split("-")
    config = dict(seed=seed, selector=selector, arm=arm, steps=192, params=3065152,
                  extra=82560, panels=dict(practice=1, validation=2, heldout=3), order=seed)
    rows = []
    for step in STEPS:
        hit = int(step > 0 and arm == "bp")
        rows.append(dict(step=step, answers_mask=[hit] * 384, groups_mask=[hit] * 192,
                         count=384, correct=384 * hit, all_correct=192 * hit,
                         by_hop=[128 * hit] * 3, student=seed, predictor=seed))
    return dict(config=config, heldout=rows, curve=[dict(step=i) for i in STEPS])


class ReportTest(unittest.TestCase):
    def setUp(self):
        self.rows = [fixture(seed, name) for seed in SEEDS for name in ARMS]

    def test_retained_and_public_aggregation(self):
        index = validate(self.rows)
        self.assertEqual(sum(retained(self.rows[0], "groups")), 192)
        self.rows[0]["heldout"][0]["groups_mask"][0] = 1
        self.rows[0]["heldout"][4]["groups_mask"][1] = 0
        self.rows[0]["heldout"][8]["groups_mask"][2] = 0
        self.assertEqual(sum(retained(self.rows[0], "groups")), 189)
        for row in public_rows(index):
            self.assertNotIn("mask", str(row))

    def test_pair_cluster_interval(self):
        index = validate(self.rows)
        effect = contrast(index, {"fixed-bp": 1, "fixed-zero": -1})
        self.assertEqual(effect["counts"], [192] * 3)
        self.assertEqual(effect["graph_interval"], [1., 1.])

    def test_missing_mismatched_and_duplicate(self):
        for bad in (self.rows[:-1], self.rows + self.rows[:1]):
            with self.assertRaises(ValueError):
                validate(bad)
        self.rows[1]["config"]["order"] = 42
        with self.assertRaisesRegex(ValueError, "Unmatched"):
            validate(self.rows)
        self.rows[0]["heldout"][2]["answers_mask"].pop()
        with self.assertRaisesRegex(ValueError, "denominator"):
            validate(self.rows)
