import unittest

import torch

from tools.residual.binding import measure, measure_initials, probes


class BindingModel(unittest.TestCase):
    def test_first_row(self):
        group = probes()[0]

        def initials(prompts):
            return [row[row.index(61) + 1] for row in prompts]

        def first_row(x):
            self.assertFalse(torch.is_grad_enabled())
            outputs = torch.zeros((24, 1, 128))
            for i, char in enumerate(initials(x.tolist())):
                outputs[i, 0, char] = 1
            return outputs

        self.assertEqual(
            list(measure(first_row, [group])), list(measure_initials(initials, [group]))
        )

    def test_nonfinite(self):
        with self.assertRaisesRegex(ValueError, "Invalid output"):
            list(measure(lambda x: torch.full((24, 1, 128), torch.nan), [probes()[0]]))
