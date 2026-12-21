import unittest

from sss.suites.ascii_school.chat import CALL, END_CALL, USER

from .call_choice import prefix, prompts


class TestChoice(unittest.TestCase):
    def test_pair(self):
        x, y = [prefix(bytes([USER]), p, "A0") for p in prompts("A0", "B1")]
        self.assertEqual(x.replace(b" and ", b" not "), y)
        self.assertEqual(x[x.index(CALL) :], y[y.index(CALL) :])
        self.assertEqual(x[-1], END_CALL)
        with self.assertRaises(ValueError):
            prompts("A0", "A0")
