import unittest
from sss.suites.ascii_school.plateau import looks, upper


class PlateauTests(unittest.TestCase):
    def test_t_upper(self):
        self.assertAlmostEqual(
            upper([-1, 0, 1], 0.025), 4.30265273 / (3**0.5), places=6
        )
        with self.assertRaises(ValueError):
            upper([0, 1], 0.025)

    def test_two_consecutive_complete_looks(self):
        rows = [dict(exact=40, fresh=20) for _ in range(64)]
        self.assertEqual(looks([rows[:31]] * 3), [])
        self.assertEqual([r["investigate"] for r in looks([rows] * 3)], [False, True])
        for key in ("exact", "fresh"):
            growing = [dict(r) for r in rows]
            for row in growing[48:]:
                row[key] += 12
            self.assertFalse(looks([growing] * 3)[-1]["investigate"])
            self.assertFalse(looks([growing, rows, rows])[-1]["investigate"])

    def test_spending(self):
        rows = [dict(exact=0, fresh=0)] * 2048
        self.assertLess(sum(2 * r["alpha"] for r in looks([rows] * 3)), 0.05)

    def test_fixed_practice(self):
        from sss.suites.ascii_school.plateau import familiar_scores, SKILLS

        data = {f"{k}-{i}": ["ascii." + k, i == 0] for k in SKILLS for i in range(8)}
        record = dict(row=dict(familiar=21), familiar=data)
        first = set(data)
        panel, scores = familiar_scores(record, first, None)
        self.assertEqual(set(scores.values()), {1})
        with self.assertRaises(ValueError):
            familiar_scores(record, set(), None)
        data["other"] = data.pop(next(iter(data)))
        with self.assertRaises(ValueError):
            familiar_scores(record, first | {"other"}, panel)
