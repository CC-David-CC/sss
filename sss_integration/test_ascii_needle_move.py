import unittest

from tools.residual.needle_move import variants
from tools.residual.needle_split import tally


class NeedleMove(unittest.TestCase):
    def test_locations(self):
        items = list(variants(16))
        self.assertEqual(len(items), 192)
        for start in range(0, len(items), 6):
            panels = []
            for name, (tokens, mask) in items[start : start + 6]:
                i = mask.index(1)
                head, *rows, pad, q = tokens[:i].split(b"\n")
                target = q.split(b"Key ")[1][:9]
                pos = next(j for j, r in enumerate(rows) if r.startswith(target + b"="))
                self.assertEqual(
                    sum(a != b for a, b in zip(target, rows[pos + 1][:9], strict=True)),
                    1,
                )
                panels.append((head, sorted(rows), pad, q, tokens[i:], mask))
                expected = {
                    "early": 0,
                    "middle": (len(rows) - 2) // 2,
                    "late": len(rows) - 2,
                }
                k = name.split("_")[0]
                step = (-1 if k == "late" else 1) if name.endswith("_adjacent") else 0
                self.assertEqual(pos, expected[k] + step)
            self.assertTrue(all(p == panels[0] for p in panels))

    def test_split(self):
        d = tally({"a": True, "b": False}, {"a": "absent", "b": "early"})
        self.assertEqual((d["absent_correct"], d["present_correct"]), (1, 0))
        with self.assertRaises(ValueError):
            tally({"a": True}, {})
