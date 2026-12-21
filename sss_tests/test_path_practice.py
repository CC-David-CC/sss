import unittest

from sss.suites.ascii_school.path_practice import lesson_set, lessons, route


class Practice(unittest.TestCase):
    def test_panels(self):
        sets = [set(), set()]
        for trial in (1, 2):
            a, x = lessons("repeat", trial)
            b, y = lessons("rename", trial)
            self.assertEqual(len(a), 576)
            self.assertEqual((a, x), lessons("repeat_aux", trial))
            self.assertEqual((b, y), lessons("rename_aux", trial))
            for i, (e, f) in enumerate(zip(a, b, strict=True)):
                self.assertEqual(e["mask"], f["mask"])
                self.assertEqual(
                    bytes(t for t, m in zip(e["targets"], e["mask"], strict=True) if m),
                    bytes(t for t, m in zip(f["targets"], f["mask"], strict=True) if m),
                )
                self.assertEqual(e == f, trial == 1 and i < 192)
            sets[0].update(x)
            sets[1].update(y)
        self.assertEqual(list(map(len, sets)), [192, 1152])

    def test_bad(self):
        with self.assertRaises(ValueError):
            list(lesson_set("rename", 48))
        with self.assertRaises(ValueError):
            route("Start at A1.\nA1->B1 A1->C1")
