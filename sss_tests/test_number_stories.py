import unittest

from sss.suites.ascii_school.number_stories import RESERVED, SKILLS, bank, order


class NumberStories(unittest.TestCase):
    def test_oracles_and_splits(self):
        train, dev = bank()
        self.assertEqual(len(RESERVED), 12)
        self.assertEqual(list(train), list(SKILLS))
        self.assertEqual([len(v) for v in dev.values()], [48]*6)
        self.assertEqual(dev["addition"][0], ("What is 2+2?", "4"))
        self.assertEqual(dev["words"][0], ("What is two plus two?", "4"))
        self.assertEqual([answer for _, answer in dev["subtraction"][::4]],
                         [str(b-a) for a, b in RESERVED])
        train_set = {p for rows in train.values() for p, _ in rows}
        self.assertFalse(any(p in train_set for rows in dev.values() for p, _ in rows))
        self.assertFalse(any("two plus two" in p or "2+2" in p for p in train_set))
        for key, rows in train.items():
            self.assertEqual(len(rows), len(set(rows)), key)
        self.assertEqual(order(train, 7310, 4), order(train, 7310, 8)[:4])
        self.assertNotEqual(order(train, 7311, 4), order(train, 7310, 4))
