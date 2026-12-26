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
        self.assertEqual(
            set(TABLES), {"reuse", "independent", "needle-control", "needle-query"}
        )
        for mode in TABLES:
            needle = mode in ("needle-control", "needle-query")
            kind = "needle-practice-v1" if needle else "table-practice-v1"
            self.assertEqual(contract("parent", mode), digest(["parent", kind, mode]))
            self.assertEqual(boundary(mode), 768 if needle else 64)
        for mode in UPDATES:
            self.assertEqual(
                contract("parent", mode), digest(["parent", "update-study-v1", mode])
            )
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

    def test_alternating(self):
        from sss.suites.ascii_school.interventions import ALTERNATING
        from math import fsum

        start = 256 * 64
        for mode in ALTERNATING:
            width = 1 if mode.startswith("step") else 64
            first = 0.1 if "low-first" in mode else 0.15
            sequence = [multiplier(mode, start + i + 1) for i in range(16 * 64)]
            self.assertEqual(sequence[:width], [first] * width)
            self.assertNotEqual(sequence[width], first)
            self.assertEqual(sequence[width * 2], first)
            self.assertEqual(sequence.count(0.1), 512)
            self.assertEqual(sequence.count(0.15), 512)
            self.assertEqual(fsum(sequence), 0.125 * 1024)
            self.assertEqual(sequence[64], multiplier(mode, start + 65))

    def test_average_batch(self):
        from sss.suites.ascii_school.interventions import paired_groups, PAIRED_BATCH
        from math import fsum

        steps = list(paired_groups(2048, 32))
        self.assertEqual(len(steps), 64)
        self.assertEqual(
            [k for i, n in steps for k in range(i, i + n)], list(range(2048))
        )
        for mode, pair in PAIRED_BATCH.items():
            rates = [multiplier(mode, 256 * 64 + j + 1) for j in range(64)]
            self.assertEqual(rates, list(pair) * 32)
            self.assertEqual(fsum(rates), 8)
            self.assertTrue(
                all(
                    n == 48 if j % 2 == 0 else n == 16 for j, (i, n) in enumerate(steps)
                )
            )
        self.assertGreater(multiplier("big-high", 16385), multiplier("big-high", 16386))
        with self.assertRaises(ValueError):
            list(paired_groups(127, 32))

    def test_actual_batch_receipt(self):
        from sss.suites.ascii_school.cycle import validate_plan
        from sss.suites.ascii_school.interventions import PAIRED_BATCH

        base = dict(tokens=50, labels=640, selection="a", steps=64, examples=2048)
        for mode, rates in PAIRED_BATCH.items():
            steps = [
                dict(lr=0.00055 * rates[i % 2], examples=(48, 16)[i % 2], labels=10)
                for i in range(64)
            ]
            trial = dict(base, batch_plan=steps)
            validate_plan(mode, 257, trial, base)
            for field in ("lr", "examples", "labels"):
                original = steps[-1][field]
                steps[-1][field] = 0
                with self.assertRaises(ValueError):
                    validate_plan(mode, 257, trial, base)
                steps[-1][field] = original
            with self.assertRaises(ValueError):
                validate_plan(mode, 257, trial, dict(base, tokens=100))

    def test_batch_order_controls(self):
        from sss.suites.ascii_school.interventions import (
            SMALL_FIRST,
            paired_groups,
            batch_order,
        )
        from sss.suites.ascii_school.cycle import validate_plan

        base = dict(tokens=123, labels=640, selection="a", steps=64, examples=2048)
        self.assertEqual(set(SMALL_FIRST), {"small-high", "small-low", "small-fixed"})
        for small in SMALL_FIRST:
            big = small.replace("small-", "big-")
            self.assertEqual(batch_order(small), (16, 48))
            self.assertEqual(batch_order(big), (48, 16))
            plan = list(paired_groups(2048, 32, small))
            self.assertEqual(
                [i for start, n in plan for i in range(start, start + n)],
                list(range(2048)),
            )
            steps = []
            for j, (_, size) in enumerate(plan):
                self.assertEqual(size, (16, 48)[j % 2])
                step = 16385 + j
                self.assertEqual(multiplier(small, step), multiplier(big, step))
                steps.append(
                    dict(lr=0.00055 * multiplier(small, step), examples=size, labels=10)
                )
            receipt = dict(base, batch_plan=steps)
            validate_plan(small, 257, receipt, base)
            with self.assertRaises(ValueError):
                validate_plan(big, 257, receipt, base)
        with self.assertRaises(ValueError):
            list(paired_groups(64, 32, "unknown"))
