"""Synthetic histories for the staged packet practice-fit follow-up."""

from copy import deepcopy
from itertools import product
import unittest

from tools.residual.reader_substeps import SIZES, turnover
from tools.residual.reader_substeps_lag import FIRST, MILESTONES, STEP
from tools.residual.reader_substeps_lag_groups import bounds, from_private, measure, native_pin, survival


def cells(masks):
    result = []
    for i, mask in enumerate(masks):
        item = dict(membership=dict(n=len(mask), strict=sum(mask)))
        if i:
            item["change"] = turnover(masks[i-1], mask)
        result.append(item)
    return result


def histories(anchor):
    sources, public = [], []
    for j, step in enumerate(range(FIRST, MILESTONES[0]+1, STEP)):
        scores = {}
        for split, size in SIZES.items():
            group = {}
            for kind, width in (("familiar", 36), ("omitted", 12)):
                n = size//24*width
                exact = n if step >= anchor else 2
                mask = [1, j%2]+[0]*(n-2)
                group[kind] = dict(groups=mask, stages=[dict(exact=exact)])
            scores[split] = dict(native=dict(cells=group))
        ref = dict(sha256=str(j), design={}, rows=[dict(step=step, model=str(j), scores=scores)])
        sources.append(ref)
        reduced = deepcopy(ref)
        for split in SIZES:
            for kind, cell in reduced["rows"][0]["scores"][split]["native"]["cells"].items():
                mask = cell.pop("groups")
                cell["membership"] = dict(n=len(mask), strict=sum(mask))
                if j:
                    before = sources[j-1]["rows"][0]["scores"][split]["native"]["cells"][kind]
                    cell["change"] = turnover(before["groups"], mask)
        public.append(reduced)
    return sources, public


class Groups(unittest.TestCase):
    def test_reconstructed_boundaries(self):
        raw, reports = histories(FIRST+STEP)
        field = deepcopy(raw[1])
        field["rows"][0]["step"] = FIRST-STEP
        field["sha256"] = "field"
        for first in (raw[0], reports[0]):
            first["design"].update(parent="field", boundary="1")
        for panel in reports[0]["rows"][0]["scores"].values():
            for cell in panel["native"]["cells"].values():
                cell["change"] = dict(retained=1, lost=1, gained=0)
        pins = [native_pin(b) for b in reports]
        original = deepcopy(raw)
        self.assertEqual(from_private(raw, pins, field), measure(reports, private=raw))
        self.assertEqual(raw, original)
        with self.assertRaisesRegex(ValueError, "field parent"):
            from_private(raw, pins, dict(field, sha256="other"))
        missing = deepcopy(reports)
        del missing[0]["rows"][0]["scores"]["fresh"]["native"]["cells"]["omitted"]["change"]
        with self.assertRaisesRegex(ValueError, "native boundary"):
            from_private(raw, [native_pin(b) for b in missing], field)
        for bad in (pins[:-1], pins[::-1], pins+[pins[-1]]):
            with self.assertRaises(ValueError):
                from_private(raw, bad, field)
        # Preserve the count but change which requests survived the boundary.
        raw[1]["rows"][0]["scores"]["validation"]["native"]["cells"]["omitted"]["groups"][:3] = [0, 1, 1]
        with self.assertRaisesRegex(ValueError, "native boundary"):
            from_private(raw, pins, field)

    def test_indistinguishable_adjacent_counts(self):
        a = [[1, 0], [0, 0], [1, 0], [1, 0]]
        b = [[1, 0], [0, 0], [0, 1], [0, 1]]
        self.assertEqual(cells(a), cells(b))
        self.assertEqual(survival(a), dict(continuous=0, returned=1, gained=0, absent=0))
        self.assertEqual(survival(b), dict(continuous=0, returned=0, gained=1, absent=1))
        for row in (a, b):
            bounds(cells(row), survival(row))

    def test_bounds(self):
        for seq in product(range(2), repeat=10):
            rows = [list(seq[i:i+2]) for i in range(0, len(seq), 2)]
            bounds(cells(rows), survival(rows))
        rows = [[1], [1], [1], [1]]
        with self.assertRaises(ValueError):
            bounds(cells(rows), dict(continuous=0, returned=1, gained=0, absent=0))
        with self.assertRaises(ValueError):
            survival([[1], [True], [0]])

    def test_short_or_missing_followup(self):
        for anchor in (MILESTONES[0]-STEP, MILESTONES[0], MILESTONES[0]+STEP):
            raw, reports = histories(anchor)
            out = measure(reports, private=raw)
            self.assertTrue(all(v is None for v in out["counts"].values()))
            self.assertEqual(out, measure(reports, saved=out))

    def test_verify_sources_and_summary(self):
        raw, reports = histories(FIRST+STEP)
        out = measure(reports, private=raw)
        self.assertEqual(6, len(out["counts"]))
        self.assertEqual(out["counts"]["fresh/omitted"]["absent"], 1)
        self.assertEqual(out, measure(reports, saved=out))
        with self.assertRaises(ValueError):
            measure(reports[1:], private=raw[1:])
        with self.assertRaises(ValueError):
            measure(reports, private=raw[::-1])
        other = deepcopy(out)
        other["counts"]["practice/familiar"]["returned"] = 2
        with self.assertRaises(ValueError):
            measure(reports, saved=other)
        raw[-1]["rows"][0]["scores"]["fresh"]["native"]["cells"]["omitted"]["groups"][:2] = [0, 0]
        with self.assertRaises(ValueError):
            measure(reports, private=raw)
