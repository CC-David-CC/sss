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

    def test_six_verified_readers(self):
        from copy import deepcopy
        import json

        from sss.records import file_sha256
        from tools.residual.reader_binding import references
        from tools.residual.reader_exchange import ROOT
        from tools.residual.reader_windows import check

        path = ROOT/"windows1.json"
        self.assertEqual(file_sha256(path), "893c4269c3b2326227dae798eceff0eb2b7b646fadb74160ff78257aa0219b3b")
        refs = references()
        data = json.loads(path.read_bytes())
        for i, (row, ref) in enumerate(zip(data, refs, strict=True)):
            good = i in (2, 4)
            self.assertEqual(check(row, ref), dict(eligible=good, passes=False, smallest=[14] if good else []))
            self.assertEqual([row["readings"][m]["joint"] for m in (6, 12, 14)],
                             {2: [5, 0, 47], 4: [1, 41, 48]}.get(i, [0]*3))
        changed = deepcopy(data[2])
        changed["readings"][6]["joint"] += 1
        with self.assertRaises(ValueError):
            check(changed, refs[2])
        with self.assertRaises(ValueError):
            check(data[4], refs[2])
