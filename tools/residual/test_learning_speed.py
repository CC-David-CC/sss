import unittest
from unittest.mock import patch

from .learning_speed import rates, read
from .skill_shortcut import labels
from .stage_pairs import DOC


class Speed(unittest.TestCase):
    def test_pending(self):
        self.assertEqual(len(list(rates([], [], 288))), 9)

    def test_bad_time(self):
        a = read(DOC.parent / "transfer-272/stage-4201-stay-272.json")
        with self.assertRaises((ValueError, RuntimeError)):
            list(
                rates(
                    [a],
                    [
                        dict(
                            a,
                            end=288,
                            rounds=[
                                dict(r, round=r["round"] + 16) for r in a["rounds"]
                            ],
                        )
                    ],
                    288,
                )
            )

    def test_labels(self):
        with patch(
            "tools.residual.skill_shortcut.verify",
            return_value=([97, 98, 99], [0, 1, 1]),
        ):
            self.assertEqual(labels({}), b"bc")
