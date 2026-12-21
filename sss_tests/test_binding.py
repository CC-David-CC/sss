import unittest

import torch

from tools.residual.binding import measure, probes, variants


class Binding(unittest.TestCase):
    def test_rotation(self):
        group = probes()[0]
        arms = dict(variants(group))

        def truth(pairs):
            return [d[m.index(1)] for d, m in pairs]

        self.assertEqual(truth(group), truth(arms["rows"]))
        self.assertEqual(truth(arms["keys"]), truth(arms["values"]))
        self.assertNotEqual(truth(group), truth(arms["keys"]))

        def first_row(x):
            outputs = torch.zeros((24, 1, 128))
            for i, row in enumerate(x.tolist()):
                outputs[i, 0, row[row.index(61) + 1]] = 1
            return outputs

        data = {r["variant"]: r for r in measure(first_row, [group])}
        for r in data.values():
            self.assertEqual(r["same_row"], 6)
            self.assertEqual(r["correct"], 1)
        self.assertEqual(data["rows"]["same_value"], 0)
        self.assertEqual(data["keys"]["same_value"], 6)
