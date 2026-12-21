from unittest import TestCase

from tools.residual.mechanism import FAMILY, episode, verify


class Controls(TestCase):
    def test_family(self):
        for t in FAMILY:
            self.assertTrue(all(list(episode(t, "family").values())[2:]))
            r = episode(t, "shortcut")
            self.assertTrue(r["interpolate"])
            self.assertEqual(r["extrapolate"], t[2] == 0)

    def test_false_trace(self):
        trace = [(x, 1, 0) for x in range(13)]
        self.assertTrue(verify((1, 0, 0), trace, (1, 0, 0)))
        trace[-1] = (12, 2, 0)
        self.assertFalse(verify((1, 0, 0), trace, (1, 0, 0)))
