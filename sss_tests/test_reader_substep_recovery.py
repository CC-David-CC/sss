import unittest

from tools.residual.reader_substeps_recovery import LABELS, audit, check, histogram, score_pin


class Recovery(unittest.TestCase):
    def test_chronological_bins_and_adjacent_intersections(self):
        histories = ["000", "001", "011", "101", "101", "110", "111"]
        counts = histogram([list(map(int, column)) for column in zip(*histories)])
        self.assertEqual(dict(zip(LABELS, counts)), {k: histories.count(k) for k in LABELS})
        cells = [
            dict(membership=dict(n=7, strict=4)),
            dict(membership=dict(n=7, strict=3), change=dict(retained=2, gained=1, lost=2)),
            dict(membership=dict(n=7, strict=5), change=dict(retained=2, gained=3, lost=1)),
        ]
        check(counts, cells)
        with self.assertRaisesRegex(ValueError, "intersection"):
            check([1, 2, 0, 0, 0, 1, 1, 2], cells)

    def test_nonconsecutive_intersection_requires_private_pairing(self):
        cells = [dict(membership=dict(n=2, strict=1)),
                 dict(membership=dict(n=2, strict=0), change=dict(retained=0, gained=0, lost=1)),
                 dict(membership=dict(n=2, strict=1), change=dict(retained=0, gained=1, lost=0))]
        for final in ([1, 0], [0, 1]):
            counts = histogram([[1, 0], [0, 0], final])
            check(counts, cells)
            self.assertEqual(counts[5], final[0])

    def test_incomplete_or_invalid_records(self):
        for masks in ([], [[], [], []], [[0], [0], [1, 0]], [[0], [True], [1]], [[1], [0], [2]]):
            with self.assertRaises(ValueError):
                histogram(masks)
        with self.assertRaisesRegex(ValueError, "cohort"):
            audit([dict(seed=7612)])
        self.assertEqual(score_pin([dict(a=1, change={})]), score_pin([dict(a=1)]))
        self.assertNotEqual(score_pin([dict(a=1)]), score_pin([dict(a=0)]))

    def test_extraction_and_public_replay(self):
        from copy import deepcopy
        from unittest.mock import patch

        from sss.suites.ascii_school.reader_substeps import SEEDS
        from tools.residual.reader_substeps import SIZES, aggregates
        from tools.residual.reader_substeps_recovery import FAMILIES, STEPS, extract

        records, histories = [], {}
        for seed in SEEDS:
            blocks = []
            for i, step in enumerate(STEPS):
                cells = {family: dict(groups=[int(i != 1), int(i == 2)]) for family in FAMILIES}
                scores = {panel: dict(native=dict(cells=deepcopy(cells))) for panel in SIZES}
                cfg = dict(arch="packet", schedule="staged", seed=seed, parent=i-1, boundary=i-1)
                blocks.append(dict(design=cfg, sha256=i, rows=[dict(model=i, step=step, scores=scores)]))
            with patch("tools.residual.reader_substeps_recovery.read", side_effect=deepcopy(blocks)):
                records.append(extract(seed, range(3)))
            previous = {}
            for block in blocks:
                aggregates(block["rows"][-1]["scores"], previous)
            histories[seed] = blocks
        with patch("tools.residual.reader_substeps_trajectories.extended_cohort",
                   return_value=(histories, STEPS)):
            self.assertIn("|7612|fresh|omitted|0|1|0|0|0|1|0|0|", audit(records))
            histories[7613][1]["rows"][0]["scores"]["fresh"]["other"] = 1
            with self.assertRaisesRegex(ValueError, "Different source"):
                audit(records)
