from unittest import TestCase

from .zero_runs import events


class TestRuns(TestCase):
    def test_return(self):
        d = dict(
            enumerate(
                [
                    (24, 6, 32),
                    (0, 0, 32),
                    (0, 0, 32),
                    (23, 8, 32),
                    (24, 0, 32),
                    (0, 0, 32),
                ],
                1,
            )
        )
        self.assertEqual(list(events(d, 2)), [(2, 5), (6, None)])
        d[2] = (0, 1, 32)
        self.assertEqual(list(events(d, 2)), [(6, None)])

    def test_alignment(self):
        from .zero_runs import shifts

        rows = [
            {"seed": 1, "skill": k, "onset": n}
            for k in ("tool_pair", "weather")
            for n in (1, 2)
        ]
        self.assertEqual(shifts(rows, 1, 4), [2, 1, 0, 1])
