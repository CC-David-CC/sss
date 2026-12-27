"""Synthetic rotations using the original score shapes, never new measurements."""

import unittest

from sss.records import digest
from tools.residual.reader_substeps_order_grid import ENDS, blocks, cohort, grid, join, measure


def fixture(original, end):
    """Copy scores to make every order effect zero, with distinct checkpoint IDs."""
    extra = {}
    for b in blocks():
        i, s, phase, step = b
        if step > end:
            continue
        old = original[i][step//12288-1]
        cfg = dict(old["design"], schedule="order", block=list(b))
        if step > 12288:
            before = (original[i][1] if i == s and step == 36864
                      else extra[i, s, phase if step == 49152 else 0, step-12288])
            cfg.update(parent=before["sha256"], boundary=before["rows"][-1]["model"])
        extra[b] = dict(old, design=cfg, sha256=digest(b))
    return extra


class RotationGrid(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = cohort("packet", "staged", ENDS[-1])

    def test_complete_grids(self):
        for end in ENDS:
            old = {s: runs[:end//12288] for s, runs in self.original.items()}
            runs = join(old, fixture(old, end), end)
            self.assertEqual(tuple(runs), grid())
            tables = measure(runs)
            self.assertEqual(len(tables["common"].splitlines()), 11)
            flips = tables["flips"].splitlines()[2:]
            self.assertEqual(len(flips), 30*(end//12288-2))
            for line in flips:
                i, stream, phase, step, name, *counts = line.strip("|").split("|")
                block = runs[int(i), int(stream), int(phase)][int(step)//12288-3]
                stage = block["rows"][-1]["scores"]["fresh"]["native"]["cells"][name]["stages"][-1]
                n = 1728 if name == "familiar" else 576
                self.assertEqual(sum(map(int, counts[2:5])), n)
                self.assertEqual(int(counts[3]), stage["exact"])
                self.assertEqual(int(counts[1].split("–")[-1]), stage["exact"]+n-stage["stop"])
                self.assertEqual(list(map(int, counts[5:])), [stage["edits"][e]["flips"] for e in
                                                              ("key", "first", "second", "order", "alternative")])
            contrasts = tables["contrasts"].splitlines()[2:]
            self.assertEqual(len(contrasts), 20*(end//12288-2))
            self.assertTrue(all(row.endswith("|0|") for row in contrasts))
            if end == 36864:
                self.assertNotIn("gates", tables)
            else:
                # The originals lost all strict V groups at both boundaries, even 7612.
                self.assertIn("|7612|7612|0|2302|1727|2288|1693|False|True|False|True|", tables["gates"])
                self.assertIn("|7613|7613|0|285|164|410|170|True|False|False|True|", tables["gates"])

    def test_wrong_parent_or_trajectory(self):
        old = self.original
        data = fixture(old, 49152)
        b = blocks()[-1]
        with self.assertRaisesRegex(ValueError, "Missing order"):
            join(old, {k: v for k, v in data.items() if k != b}, 49152)
        with self.assertRaisesRegex(ValueError, "Duplicate continuation"):
            join(old, {**data, b: dict(data[b], sha256=data[blocks()[-2]]["sha256"])}, 49152)
        for key in ("parent", "boundary", "seed"):
            wrong = dict(data[b], design=dict(data[b]["design"], **{key: "wrong"}))
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "Different history"):
                join(old, {**data, b: wrong}, 49152)
        with self.assertRaisesRegex(ValueError, "Incomplete original"):
            join(old, data, 36864)
