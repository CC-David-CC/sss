import unittest

from sss.suites.ascii_school.move_dialogue import (
    KINDS, ARMS, FINAL, PIVOT, WORDS, check, source, weight,
)


class Moves(unittest.TestCase):
    def test_timing_and_exposure(self):
        for arm in ARMS:
            total = sum(weight(arm, i) for i in range(1, FINAL+1))
            self.assertEqual(total, {"always": 1024, "never": 0}.get(arm, 512))
            self.assertEqual(weight(arm, 128), 0)
        self.assertEqual(weight("early", PIVOT), 1.)
        self.assertEqual(weight("early", PIVOT+1), 0.)
        self.assertEqual(weight("late", PIVOT+1), 1.)
        with self.assertRaises(ValueError):
            weight("missing", 128)

    def test_balanced_dialogue_and_edit_logic(self):
        train, val, fingerprints = source()
        self.assertEqual(fingerprints, [
            "5c0a6dd6af0d49fe9646dc581ef61435a73ed4494371a865f30daed2a3894452",
            "3ee2c61973840017b0f9c293f3de0cf00463d15f52215a658a8b87301af68db3"])
        def pairs(rows):
            return {(t[i], t[i+3]) for t in rows for i in (0, 8)}
        self.assertFalse(pairs(train) & pairs([r for g in val for r in g]))
        self.assertEqual(len({x[:40] for x in train}), 768)
        self.assertEqual(len(val), 48)
        for group in val:
            base = group[0]
            now = WORDS[base[37]] == "now"
            for kind, t in zip(KINDS, group, strict=True):
                changes = {"other", "time", "destination" if now else "origin"}
                self.assertEqual(base[42] != t[42], kind in changes)
                if kind == "speaker":
                    self.assertNotEqual(base[49:], t[49:])
        with self.assertRaisesRegex(ValueError, "solution"):
            check(train[0][:42]+(0,)+train[0][43:])
