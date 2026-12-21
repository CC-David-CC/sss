import unittest

from .call_cues import CALL, USER, prefix, variants


class TestCues(unittest.TestCase):
    def test_matched(self):
        p = prefix(
            bytes([USER]), "Read boxes A0 and B1. Give both words in that order.", "A0"
        )
        v = variants(p)
        self.assertEqual(p, v["original"])
        self.assertEqual(len(v), 12)
        for k in ("padded_long", "no_both", "blank_suffix"):
            self.assertEqual(len(p), len(v[k]))
        for noun in ("box", "boxes"):
            self.assertEqual(
                v[noun + "_and"].replace(b" and ", b" not "), v[noun + "_not"]
            )
        for row in v.values():
            self.assertEqual(row[row.index(CALL) :], p[p.index(CALL) :])
