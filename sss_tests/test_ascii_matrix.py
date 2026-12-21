import unittest
from sss.suites.ascii_school.results_matrix import match, paired_times, summaries


class Matrix(unittest.TestCase):
    def test_panels(self):
        ref = dict(selection=2, fresh_panel=3, tokens=4, round=1)
        match([ref], [ref])
        for key in ref:
            with self.assertRaises(ValueError):
                match([ref], [dict(ref, **{key: 9})])

    def test_balanced_times(self):
        def trial(seed):
            return dict(
                seed=seed,
                warmup=4,
                pairs=[
                    dict(
                        block=i,
                        first="fp16" if i % 2 else "bf16",
                        tokens=12,
                        bf16=3,
                        fp16=4,
                    )
                    for i in range(24)
                ],
            )

        t = [trial(i) for i in (4201, 4202, 4203)]
        self.assertEqual(paired_times(t)[0], (4201, 4, 3))
        t[1]["pairs"][8]["tokens"] += 1
        with self.assertRaises(ValueError):
            paired_times(t)

    def test_unequal_or_duplicate_windows(self):
        row = dict(group="update", mode="q3", seed=1, round=1)
        for last in (row, dict(row, round=3), dict(row, seed=2, round=2)):
            with self.assertRaises(ValueError):
                list(summaries([row, last]))
