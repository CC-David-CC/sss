import unittest

from .stage_skills import SKILLS, pairs


class Skills(unittest.TestCase):
    def test_pairs(self):
        a = {(s, i): (s, i < 4) for s in SKILLS for i in range(8)}
        b = {(s, i): (s, i % 2 == 0) for s in SKILLS for i in range(8)}
        self.assertEqual(set(pairs(a, b).values()), {2})
        key = next(iter(a))
        for v in ((key[0], 1), ("missing", True)):
            with self.assertRaises(ValueError):
                pairs(a, {**b, key: v})
        b.pop(key)
        with self.assertRaises(ValueError):
            pairs(a, b)
        a.pop(key)
        with self.assertRaises(ValueError):
            pairs(a, b)
