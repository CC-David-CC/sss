import unittest

from tools.residual.reader_windows import decomposition


class Windows(unittest.TestCase):
    def test_additions_and_regressions(self):
        counts = [int(m & 1)+int(bool(m & 2) and not m & 4) for m in range(16)]
        edges = []
        for m in range(16):
            for j in range(4):
                n = m | (1 << j)
                if n != m:
                    delta = counts[n]-counts[m]
                    edges.append(dict(source=m, target=n, gained=max(0, delta), lost=max(0, -delta)))
        effects = [1., .5, -.5, 0.]
        decomposition(counts, edges, effects)
        with self.assertRaises(ValueError):
            decomposition(counts, edges[1:]+[edges[1]], effects)
        with self.assertRaises(ValueError):
            decomposition(counts, edges, effects[::-1])
        edges[-1]["lost"] += 1
        with self.assertRaises(ValueError):
            decomposition(counts, edges, effects)
