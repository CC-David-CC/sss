import unittest
from collections import Counter
from sss.suites.ascii_school.retrieval import panel
from sss.suites.ascii_school.chat import END_TURN, TOOLS, USER, EOM


class Retrieval(unittest.TestCase):
    def test_matched_groups(self):
        rows = list(panel())
        self.assertEqual(len(rows), 576)
        counts = Counter()
        for i, ((size, width, tool, pos), (data, mask), others) in enumerate(rows):
            counts[size, width, tool, pos] += 1
            self.assertEqual(TOOLS in data, tool)
            self.assertEqual(len(others), size - 1)
            target = data[mask.index(1) : -1]
            self.assertEqual(len(target), width)
            self.assertEqual(data[-1], END_TURN)
            self.assertNotIn(target[0], others)
            start = data.index(USER) + 1
            lines = data[start : data.index(EOM, start)].splitlines()
            self.assertEqual(len(lines), size + 1)
            self.assertEqual(lines[1 + pos][3:], target)
            self.assertEqual(lines[0].split()[5][:2], lines[1 + pos][:2])
            self.assertEqual(
                data[start:], rows[i ^ 1][1][0][rows[i ^ 1][1][0].index(USER) + 1 :]
            )
        for (size, _, _, _), n in counts.items():
            self.assertEqual(n * size, 48)
        with self.assertRaises(ValueError):
            list(panel(7))

    def test_swapped_query_same_table(self):
        from sss.suites.ascii_school.retrieval import key_swaps

        groups = {}
        for (i, tool, pos), (data, mask) in key_swaps():
            start = data.index(USER) + 1
            lines = data[start : data.index(EOM, start)].splitlines()
            table = tuple(lines[1:])
            self.assertEqual(lines[0].split()[5][:2], table[pos][:2])
            self.assertEqual(data[mask.index(1) : -1], table[pos][3:])
            groups.setdefault((i, tool, table), set()).add(pos)
        self.assertEqual(len(groups), 96)
        self.assertTrue(all(len(v) == 6 for v in groups.values()))
