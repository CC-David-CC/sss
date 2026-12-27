"""Expose shortcut readers and prove what differs between the matched training streams."""

import tempfile
import unittest
from collections import Counter
from pathlib import Path

from sss.records import file_sha256
from sss.suites.episodic_memory.algebra import MODES
from sss.suites.episodic_memory.field_practice import (
    ARMS,
    BASE,
    PANELS,
    aggregate,
    blocks,
    changed_groups,
    cost,
    encoded,
    groups,
)
from sss.suites.episodic_memory.game import practice
from sss.suites.episodic_memory.lexicon import LABEL, packed, prompt
from sss.suites.episodic_memory.second_call import prefixes
from tools.residual.field_exposure import exposures
from tools.residual.prepare_fields import prepare


class FieldPractice(unittest.TestCase):
    def test_block(self):
        block = list(blocks(16))
        self.assertEqual(
            [t for row in block for t in row["ordinary"]], list(practice(BASE, BASE + 16 * 8))
        )
        for i, d in enumerate(block):
            a, b = d["together"][-2:]
            self.assertTrue(all(row[:6] == d["ordinary"][:6] for row in d.values()))
            self.assertEqual(d["apart"][:-1], d["together"][:-1])
            self.assertEqual(d["apart"][-1], block[i ^ 4]["together"][-1])
            self.assertEqual(a.steps[0], b.steps[0])
            self.assertEqual((a.task.skill, b.task.skill), ("follow", "follow_actor"))
            self.assertNotIn("follow_actor", [t.task.skill for t in d["ordinary"]])
            self.assertFalse(
                {"grandparent", "follow_parent", "recover_actor"}
                & {t.task.skill for rows in d.values() for t in rows}
            )

    def test_byte_multisets(self):
        for mode in MODES:
            rows = list(encoded(16, mode))
            for batch in rows:
                self.assertEqual(cost(batch["apart"]), cost(batch["together"]))
                self.assertTrue(all(any(k >= LABEL for k in row) for arm in ARMS for row in batch[arm]))
            for start in (0, 8):
                by_arm = [
                    Counter(k for row in rows[start : start + 8] for k in row[a])
                    for a in ("together", "apart")
                ]
                self.assertEqual(*by_arm)

    def test_value_and_id_edits(self):
        for name in PANELS:
            for g in groups(name):
                for (_, a), (_, b) in zip(g[:2], g[2:], strict=True):
                    self.assertEqual(a.task, b.task)
                    self.assertEqual(a.answer, b.answer)
                    self.assertNotEqual(a.steps[1][0].arg, b.steps[1][0].arg)
                    for mode in MODES:
                        x, y = (prefixes(t, mode) for t in (a, b))
                        self.assertEqual(x[0], y[0])
                        self.assertEqual(sum(u != v for u, v in zip(x[1][0], y[1][0], strict=True)), 1)
                        self.assertEqual(prefixes(a, mode, True), prefixes(b, mode, True))
                for i in (0, 2):
                    x, y = (prompt(t.task) for _, t in g[i : i + 2])
                    self.assertEqual(sum(u != v for u, v in zip(x, y, strict=True)), 1)
                    self.assertTrue(g[i][0].split == "atomic" and g[i][0].seed == 8423)
        for g in changed_groups():
            for (_, a), (_, b) in zip(g[:2], g[2:], strict=True):
                self.assertNotEqual(a.answer, b.answer)
                for mode in MODES:
                    self.assertEqual(prefixes(a, mode), prefixes(b, mode))
                    self.assertEqual(
                        packed(a, mode, "blind")[: len(prefixes(a, mode, True)[1][0])],
                        packed(b, mode, "blind")[: len(prefixes(b, mode, True)[1][0])],
                    )

    def test_intersections(self):
        self.assertEqual(
            aggregate([[1, 0, 1, 0], [1, 1, 1, 1], [0, 1, 0, 1]]),
            dict(n=3, strict=1, text=2, actor=2, original=1, swapped=1, items=8),
        )
        for bad in ([], [[1, 1, 1]], [[1, 1, 2, 1]], [[1, 1, 0.0, 0]]):
            with self.assertRaises(ValueError):
                aggregate(bad)

    def test_incomplete(self):
        for n in (-8, 0, 1, 9, 16.0, True, 12296):
            with self.assertRaises(ValueError):
                list(blocks(n))
        with self.assertRaises(ValueError):
            list(groups("test"))

    def test_assigned_and_coincidental_matches(self):
        result = exposures(16)
        self.assertEqual(result["ordinary"].get("link-actor", 0), 0)
        for key in ("link-actor", "link-read", "last-read"):
            self.assertEqual(result["apart"][key], result["together"][key])
        self.assertEqual(result["together"]["same_key_and_result"], 16)
        self.assertLess(result["apart"]["same_key_and_result"], 16)

    def test_write_once(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            a = prepare(root / "a", updates=8)
            self.assertEqual(a, prepare(root / "b", updates=8))
            for key in ARMS:
                self.assertEqual(a["pins"][key], file_sha256(root / "a" / key))
            self.assertEqual(len(set(a["pins"].values())), 3)
            with self.assertRaises(FileExistsError):
                prepare(root / "a", updates=8)
