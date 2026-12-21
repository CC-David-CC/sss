import unittest

from tools.residual.needle_effect import contrast


class Contrast(unittest.TestCase):
    def test_turnover(self):
        a = {k: ("needle" if k < 8 else "read", k == 0) for k in range(168)}
        b = a | {0: ("needle", False), 1: ("needle", True)}
        positions = {k: "absent" if k == 0 else "middle" for k in range(8)}
        r = contrast(a, b, positions)
        self.assertEqual(
            (r["control_absent"], r["query_present"], r["lost"], r["recovered"]),
            (1, 1, 1, 1),
        )
        for bad in (b | {1: ("read", True)}, b | {2: ("needle", 1)}, {}):
            with self.assertRaises(ValueError):
                contrast(a, bad, positions)
