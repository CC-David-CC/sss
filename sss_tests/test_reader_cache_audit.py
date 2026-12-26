import unittest

from tools.residual.reader_cache import ARMS, assess, replay


def contrast(groups):
    a = groups["pair"]
    return {k: dict(delta=a-b, low=a-b, high=a-b, retained=min(a, b),
                    lost=max(0, b-a), gained=max(0, a-b)) for k, b in groups.items() if k != "pair"}


class CacheEvidence(unittest.TestCase):
    def test_independent_questions(self):
        groups = dict.fromkeys(ARMS, 39)
        groups.update(pair=44, full=48, free=48)
        diff = contrast(groups)
        self.assertEqual(assess(groups, diff, True), dict(eligible=True, renewal=True, second=True))
        self.assertFalse(any(assess(groups, diff, False).values()))
        diff["single"]["low"] = 0
        self.assertEqual(assess(groups, diff, True), dict(eligible=True, renewal=True, second=False))
        diff["shift"]["low"] = 0
        self.assertFalse(assess(groups, diff, True)["renewal"])
        groups["full"] = 43
        self.assertFalse(assess(groups, contrast(groups), True)["eligible"])
        groups.update(full=48, pair=43, shift=0, stale=0, sham=0)
        self.assertFalse(assess(groups, contrast(groups), True)["renewal"])
        diff = contrast(groups)
        diff["stale"]["gained"] += 1
        with self.assertRaises(ValueError):
            assess(groups, diff, True)
        with self.assertRaises(ValueError):
            assess(groups, {}, True)

    def test_logit_tolerance_and_sham(self):
        data = {k: dict(changed=0, outside=0, maximum=.000011) for k in ("stale", "full", "free", "sham")}
        self.assertTrue(replay(data))
        data["sham"].update(outside=1, maximum=.001)
        self.assertTrue(replay(data))
        data["sham"]["changed"] = 1
        self.assertFalse(replay(data))
        data["sham"]["changed"] = 0
        data["full"].update(outside=1, maximum=.001)
        self.assertFalse(replay(data))
        data["full"]["outside"] = 0
        data["free"]["changed"] = 1
        self.assertFalse(replay(data))
        del data["free"]
        with self.assertRaises(ValueError):
            replay(data)
