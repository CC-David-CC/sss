import unittest
from sss.suites.ascii_school.interventions import (
    TABLES,
    UPDATES,
    boundary,
    contract,
    multiplier,
)
from sss.records import digest


class Intervention(unittest.TestCase):
    def test_identity(self):
        self.assertEqual(
            len({contract("parent", m) for m in TABLES + UPDATES}),
            len(TABLES + UPDATES),
        )
        for mode in TABLES:
            self.assertEqual(
                contract("parent", mode), digest(["parent", "table-practice-v1", mode])
            )
            self.assertEqual(boundary(mode), 64)
        for mode in UPDATES:
            self.assertEqual(boundary(mode), 256)

    def test_scale(self):
        start = 256 * 64
        with self.assertRaises(ValueError):
            multiplier("quarter", start)
        for step in (start + 1, start + 64, start + 32 * 64, start + 64 * 64):
            for name, factor in zip(
                ("double", "half", "eighth", "sixteenth"),
                (2, 0.5, 0.125, 0.0625),
                strict=True,
            ):
                self.assertEqual(multiplier(name, step), factor)
            self.assertEqual(multiplier("constant", step), 1)
            self.assertEqual(multiplier("quarter", step), 0.25)
        self.assertAlmostEqual(multiplier("cosine", start + 16 * 64), 0.625)
        self.assertEqual(multiplier("cosine", start + 32 * 64), 0.25)
        self.assertEqual(multiplier("cosine", start + 64 * 64), 0.25)

    def test_match(self):
        from sss.suites.ascii_school.update_report import verify

        parent = [{} for i in range(256)]
        row = dict(selection=1, tokens=1, fresh_panel=1, familiar_panel=1, round=257)
        verify(parent + [row], parent + [dict(row, exact=3)])
        for k in row:
            with self.assertRaises(ValueError):
                verify(parent + [row], parent + [dict(row, **{k: 2})])
        with self.assertRaises(ValueError):
            verify(parent, parent)
