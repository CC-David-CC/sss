import unittest

from .alphabet_error import bucket


class Alphabet(unittest.TestCase):
    def test_positions(self):
        answer = b"ab c d e"
        target = b"!" + answer + b"."
        self.assertEqual(bucket(answer, target, target), "exact")
        for i, expected in enumerate(
            [
                "wrapper",
                "initial1",
                "inside",
                "separator",
                "initial2",
                "separator",
                "initial3",
                "separator",
                "initial4",
                "wrapper",
            ]
        ):
            prediction = target[:i] + b"?" * (len(target) - i)
            self.assertEqual(bucket(answer, target, prediction), expected)
        with self.assertRaises(ValueError):
            bucket(answer, target, target[:-1])
