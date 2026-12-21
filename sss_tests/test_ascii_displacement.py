import unittest

from sss.suites.ascii_school.displacement import movement, responses, tables


class Displacement(unittest.TestCase):
    def test_design(self):
        panels = list(tables())
        self.assertEqual(len(panels), 48 * 4)
        for i, (_, width, offset, group) in enumerate(panels):
            control = panels[i // 4 * 4][3]
            for j, (data, mask) in enumerate(group):
                body = data[: mask.index(1) - 2].split(b". Give it exactly.\n")[1]
                lines = body.splitlines()
                key, value = lines[(j - offset) % 6].split(b"=", 1)
                self.assertIn(b"next to " + key + b".", data)
                self.assertEqual(value, data[mask.index(1) : -1])
                source, original = control[j]
                self.assertEqual(value, source[original.index(1) : -1][:width])

    def test_interventions(self):
        keys = list(range(6))
        self.assertEqual(movement(keys, keys)["right_both"], 6)
        self.assertEqual(movement([1] * 6, [4] * 6)["same_row"], 6)
        self.assertEqual(movement([1] * 6, [1] * 6)["right_both"], 1)
        self.assertEqual(movement([-1] * 6, [-1] * 6)["same_value"], 0)
        self.assertEqual(responses([8, 4, 1, 2, 3, 4], keys, 3), [-1, 4, 1, 2, 3, 4])
        with self.assertRaises(ValueError):
            movement(keys, [6] * 6)

    def test_key_advantage(self):
        from sss.suites.ascii_school.row_analysis import outcomes

        row = {
            "distinct": 1,
            "changed": 0,
            "first": 1,
            "exact": 1,
            "shift": 0,
            "correct_p": 1 / 6,
            "chosen": [3] * 6,
            "copied": [3] * 6,
        }
        self.assertEqual(outcomes(row)["exact_advantage_pp"], 0)
        correct = dict(
            row,
            chosen=list(range(6)),
            copied=list(range(6)),
            distinct=6,
            changed=15,
            first=6,
            exact=6,
        )
        self.assertEqual(outcomes(correct)["exact_advantage_pp"], 100)
        with self.assertRaises(ValueError):
            outcomes(dict(row, copied=[2] * 6))
