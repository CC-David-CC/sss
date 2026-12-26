import unittest

from tools.residual.binding import measure_initials, probes, variants


class Binding(unittest.TestCase):
    def test_rotation(self):
        group = probes()[0]
        arms = dict(variants(group))

        def truth(pairs):
            return [d[m.index(1)] for d, m in pairs]

        self.assertEqual(truth(group), truth(arms["rows"]))
        self.assertEqual(truth(arms["keys"]), truth(arms["values"]))
        self.assertNotEqual(truth(group), truth(arms["keys"]))

        def first_row(prompts):
            return [row[row.index(61) + 1] for row in prompts]

        data = {r["variant"]: r for r in measure_initials(first_row, [group])}
        for r in data.values():
            self.assertEqual(r["same_row"], 6)
            self.assertEqual(r["correct"], 1)
        self.assertEqual(data["rows"]["same_value"], 0)
        self.assertEqual(data["keys"]["same_value"], 6)

    def test_invalid_predictions(self):
        group = probes()[0]
        for values in ([0] * 23, [128] * 24, [-1] * 24, [0.5] * 24):
            with self.assertRaisesRegex(ValueError, "one ASCII prediction"):
                list(measure_initials(lambda prompts: values, [group]))
