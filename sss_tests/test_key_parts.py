import unittest

from sss.suites.ascii_school.key_parts import panel


class KeyParts(unittest.TestCase):
    def test_isolated(self):
        rows = list(panel())
        self.assertEqual(len(rows), 192)
        self.assertEqual(rows, list(panel()))
        for (index, a, b), (x, m), truth in rows:
            _, (base, mask), expected = rows[index * 4]
            self.assertEqual((m, truth), (mask, expected))
            self.assertEqual(
                sum(i != j for i, j in zip(x, base, strict=True)), int(a) + int(b)
            )
            self.assertEqual(x[m.index(1)], truth[0])
            table = x.split(b"Give it exactly.\n")[1][: 6 * 10 - 1]
            pairs = dict(row.split(b"=", 1) for row in table.splitlines())
            self.assertEqual(len(pairs), 6)
            target = list(pairs)[index % 6]
            self.assertEqual(pairs[target], x[m.index(1) : -1])
            for slot, enabled in enumerate([a, b]):
                others = [
                    v[0]
                    for k, v in pairs.items()
                    if k != target and k[slot] == target[slot]
                ]
                self.assertEqual(others, [truth[slot + 1]] if enabled else [])

    def test_balance(self):
        for n in [0, 5, True, 6.0]:
            with self.assertRaises(ValueError):
                list(panel(n))
