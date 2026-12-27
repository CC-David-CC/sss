"""Practice exposure is a property of the serialized stream, not model behavior."""

import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.residual import field_coverage as coverage


class FieldCoverage(unittest.TestCase):
    def test_order_counts_and_sqlite(self):
        index, pins = coverage.prefix(10000)
        self.assertEqual(pins, [coverage.PINS[0]])
        self.assertEqual((index.n, index.total, index.labels), (10000, 326687, 102554))
        self.assertEqual(index.report("fresh")["questions"]["exact"], 64)
        wording = index.report("wording")
        self.assertEqual(wording["first"]["exact"], 128)
        self.assertEqual(wording["questions"], dict(
            items=128, exact=0, uncovered=128, unseen_tokens=["follow"]))
        self.assertEqual(index.report("schema")["first"]["unseen_tokens"], ["origin"])
        with self.assertRaisesRegex(ValueError, "scale"):
            coverage.prefix(16)
        with patch.object(coverage, "PINS", ("0" * 64,)):
            with self.assertRaisesRegex(ValueError, "parent shard"):
                coverage.prefix(10000)

    def test_distinguish_initial_from_later_commands(self):
        for w, t in next(coverage.groups()):
            index = coverage.Coverage()
            row = coverage.packed(t, "compact")
            index.add(row + [coverage.PAD] * (coverage.WIDTH - len(row)))
            self.assertEqual(index.questions, {coverage.units(t.task.prompt)})
            for i, (action, _) in enumerate(t.steps):
                call = coverage.units(coverage.render(action, "compact", w.schema))
                self.assertEqual(call in index.calls, i == 0)
                self.assertLessEqual(set(call), index.tokens)
            self.assertNotIn(coverage.PAD, index.tokens)
            self.assertEqual(index.total, len(row))
            self.assertEqual(index.labels, sum(t >= coverage.LABEL for t in row))

    def test_written_rows_are_pinned_and_parent_is_unchanged(self):
        prefix = coverage.Coverage()
        data = coverage.ROW.pack(*next(coverage.recreate(coverage.world("practice", 1))))
        pin = hashlib.sha256(data).hexdigest()
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"one"
            path.write_bytes(data)
            with self.assertRaisesRegex(ValueError, "continuation length"):
                coverage.continuation(prefix, path, pin)
            with self.assertRaisesRegex(ValueError, "Different continuation"):
                coverage.continuation(prefix, path, "0" * 64)
            path.write_bytes(data[:-1])
            with self.assertRaisesRegex(ValueError, "Truncated"):
                coverage.continuation(prefix, path, pin)
            self.assertEqual((prefix.n, prefix.total, prefix.tokens), (0, 0, set()))
