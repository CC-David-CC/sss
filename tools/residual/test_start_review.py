from itertools import product
from unittest import TestCase

from .start_review import MODES, SEEDS, review


class TestReview(TestCase):
    def test_screen(self):
        rows = [
            {
                "seed": s,
                "mode": m,
                "step": i,
                "init_s": 0,
                "train_s": i,
                "train_nll": 1,
                "grad_norm": 1,
                "held_nll": 1 + (m == "random"),
            }
            for s, m, i in product(SEEDS, MODES, range(1, 9))
        ]
        self.assertEqual(review(rows)[1][3], -1)
        for bad in (
            rows[:-1],
            rows + [rows[0]],
            [dict(rows[0], held_nll="nan")] + rows[1:],
            [dict(rows[0], train_s=3)] + rows[1:],
        ):
            with self.assertRaises(ValueError):
                review(bad)
