import unittest

from sss.suites.ascii_school.chat import text
from sss.suites.ascii_school.equal_practice import groups, mix


class Matched(unittest.TestCase):
    def test_design(self):
        base = [list(range(576))] * 2
        for seed in (4201, 4202, 4203):
            p, s = [mix(base, a, seed, set()) for a in "PS"]
            for x, y in zip(p, s, strict=True):
                for i in range(0, 576, 24):
                    self.assertEqual(x[i : i + 20], base[0][i : i + 20])
                    self.assertEqual(x[i : i + 20], y[i : i + 20])
                    a, b = x[i + 20 : i + 24], y[i + 20 : i + 24]
                    self.assertEqual([e["mask"] for e in a], [e["mask"] for e in b])
                    self.assertEqual(len({e["lesson_id"] for e in a + b}), 7)
                for i in range(0, 576, 96):

                    def keys(rows, i=i):
                        return sorted(
                            e["lesson_id"]
                            for e in rows[i : i + 96]
                            if isinstance(e, dict)
                        )

                    self.assertEqual(keys(x), keys(y))
            for quartet in groups(seed):
                pairs = [text(row["items"][0]).splitlines()[1:] for row in quartet]
                self.assertEqual(len({a for a, b in pairs}), 2)
                self.assertTrue(all(" " in a and " " in b for a, b in pairs))
                self.assertEqual(
                    sorted(a == b for a, b in pairs), [False, False, True, True]
                )
            with self.assertRaisesRegex(ValueError, "overlap"):
                mix(base, "S", seed, {next(groups(seed))[0]["id"]})

    def test_scoring(self):
        from sss.suites.ascii_school.equal_practice import assess, probes

        ids = [k for k, _ in probes()]
        for n, expected in [(0, 0), (3, 0), (4, 1), (191, 47), (192, 48)]:
            result = assess(None, lambda *args, n=n: (ids[:n], 0))
            self.assertEqual((result["exact"], result["complete"]), (n, expected))
        with self.assertRaisesRegex(ValueError, "Foreign"):
            assess(None, lambda *args: (["missing"], 0))

    def test_replay_guard(self):
        from sss.suites.ascii_school.equal_practice import replay

        base = [list(range(576))] * 2
        with self.assertRaisesRegex(ValueError, "Short pool"):
            replay(base, [], 4201, set())
        with self.assertRaisesRegex(ValueError, "overlap"):
            replay(base, [{"id": "held", "skill": "copy"}], 4201, {"held"})

    def test_blocked(self):
        from collections import Counter

        from sss.suites.ascii_school.equal_practice import blocked

        original = [[{"lesson_id": i} for i in range(576)]] * 2
        for batch in blocked(original, 4201):
            ids = [x["lesson_id"] for x in batch]
            for start in range(0, 576, 96):
                self.assertEqual(
                    sorted(ids[start : start + 96]), list(range(start, start + 96))
                )
            for start in range(0, 576, 24):
                self.assertEqual(
                    ids[start + 20 : start + 24], list(range(start + 20, start + 24))
                )
                self.assertEqual(
                    sorted(Counter(x % 24 for x in ids[start : start + 20]).values()),
                    [4] * 5,
                )
