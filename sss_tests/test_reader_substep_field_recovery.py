import unittest

from tools.residual.reader_substeps_field_recovery import histogram, reconcile
from tools.residual.reader_compose import turnover


def example(paths):
    rows = list(zip(*(map(int, path) for path in paths), strict=True))
    cells = [dict(membership=dict(n=len(row), strict=sum(row))) for row in rows]
    for i in range(1, len(rows)):
        cells[i]["change"] = turnover(rows[i-1], rows[i])
    return histogram(rows, len(paths)), cells


class Recovery(unittest.TestCase):
    def test_different_returns_same_adjacent_counts(self):
        a, cells = example(("1011", "0000"))
        b, other = example(("1000", "0011"))
        self.assertEqual(cells, other)
        self.assertEqual(reconcile(a, cells, 2), (1, 1, 0, 0, 0, 0))
        self.assertEqual(reconcile(b, cells, 2), (1, 0, 0, 0, 1, 0))

    def test_every_pattern_and_bad_pairs(self):
        a, cells = example([f"{i:04b}" for i in range(16)])
        self.assertEqual(a, [1]*16)
        self.assertEqual(reconcile(a, cells, 16), (4, 1, 1, 1, 1, 1))
        cells[-1]["change"]["lost"] += 1
        with self.assertRaisesRegex(ValueError, "overlap"):
            reconcile(a, cells, 16)
        for bad in ([True]+a[1:], a[:-1], [0]+a[1:]):
            with self.assertRaisesRegex(ValueError, "histogram"):
                reconcile(bad, cells, 16)
        for bad in ([[0]]*3, [[0]]*3+[[True]], [[0]]*3+[[]]):
            with self.assertRaises(ValueError):
                histogram(bad, 1)

    def test_final_counts(self):
        import json
        from sss.records import file_sha256
        from tools.residual.reader_substeps_long import ROOT, load
        from tools.residual.reader_substeps_field_pairs import report as paired
        from tools.residual.reader_substeps_field_recovery import report

        runs = load(49152)
        body = (ROOT/"P4-49152.md").read_text()
        for name, pin, fn in (
            ("pairs", "91f30cca30f5725ee73d93e6b319b0050f3d6be3d4ea85587a32a051bbc34c09", paired),
            ("recovery", "ba4962d7c5c2f4b03a92d2a134e607ceab511de10da5cefd74ac0553acba7ff4", report),
        ):
            path = ROOT/f"p4-{name}-49152.json"
            self.assertEqual(file_sha256(path), pin)
            data = json.loads(path.read_bytes())
            self.assertEqual(body.count(fn(runs, data)), 1)
            data["7614"]["pins"].reverse()
            with self.assertRaisesRegex(ValueError, "Different"):
                fn(runs, data)
