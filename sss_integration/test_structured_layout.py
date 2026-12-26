from hashlib import sha256
from io import BytesIO, StringIO
import json
import unittest

import torch

from sss.suites.ascii_school.structured_teaching import panels
from tools.residual.structured_layout import reading, reduce_reading
from .structured_layout import CELLS, COPY, SEEDS, epoch, order, run, schedule
from .structured_rebinding import transform
from .structured_teaching import batch


class Layout(unittest.TestCase):
    def test_rotation(self):
        jobs = schedule()
        self.assertEqual(len(jobs), 30)
        self.assertEqual(set(jobs), {(s, a) for s in SEEDS for a in COPY+CELLS})
        self.assertTrue(all(c in COPY for _, c in jobs[:6]))
        self.assertEqual(jobs[6:9], [(7683, "packet_on_fixed"), (7684, "packet_off_fixed"),
                                     (7685, "sequence_off_order")])
        for i in range(6, 30, 3):
            self.assertEqual(tuple(s for s, _ in jobs[i:i+3]), SEEDS)

    def test_epoch_before_order(self):
        bank = batch([g["original"] for g in panels()["practice"]], "cpu")
        for j in (0, 1, 127):
            changed, _ = transform(bank, "order", j)
            for seed in SEEDS:
                ids = order(seed, False, 128)
                inverse = torch.tensor(ids[j*768:(j+1)*768]).argsort()
                for change, expected in ((True, changed), (False, bank)):
                    blocks = epoch(bank, ids, j, change, "cpu")
                    for parts, gold in zip(zip(*blocks), expected, strict=True):
                        self.assertTrue(torch.equal(torch.cat(parts)[inverse], gold))

    def test_run_and_private_snapshot(self):
        initial = set()
        for cell in ("packet_copy", "sequence_on_order", "packet_off_fixed"):
            stream, snapshot = StringIO(), BytesIO()
            receipt = run(SEEDS[0], cell, stream, snapshot, mini=True)
            info, *rows = map(json.loads, stream.getvalue().splitlines())
            initial.add(info["initial"])
            self.assertEqual([r["step"] for r in rows], info["steps"])
            self.assertEqual(info["train_tokens"], 96*8*(8 if cell in COPY else 100))
            self.assertEqual(info["restart"]["step"], 2)
            self.assertEqual(sha256(snapshot.getbuffer()).hexdigest(), receipt["sha256"])
            snapshot.seek(0)
            state = torch.load(snapshot, weights_only=True)
            self.assertEqual(state["design"], info)
            self.assertEqual(state["model"], rows[-1]["model"])
            self.assertEqual(state["cursor"], 96)
            self.assertTrue(all(int(v["step"]) == 96 for v in state["opt"]["state"].values()))
            self.assertEqual(state["taught"], "_on_" in cell)
            previous = None
            for i, row in enumerate(rows):
                # Only the GPU high-water mark is unavailable on this CPU fixture.
                compact = reduce_reading(dict(row, peak=1), rows[i-1] if i else None)
                reading(compact, previous, cell in COPY, "_on_" in cell, cell.endswith("_order"))
                self.assertIsInstance(compact["groups"], int)
                previous = compact
                self.assertEqual(row["controls"]["oracle"]["groups"], 48)
                if cell != "sequence_on_order":
                    self.assertEqual(row["fit"], row["transformed"])
        self.assertEqual(len(initial), 1)
