"""A tied score can hide a new set of successes on every table."""

from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from sss.records import digest, file_sha256
from tools.residual import reader_substeps_order_turnover as study
from tools.residual.reader_substeps_order_pairs import SIZES, WIDTHS


def fixture(root):
    arms, refs, measured, paths = {}, {}, {}, []
    for cell in study.grid():
        i, s, p = cell
        tag = digest(cell)
        path = root/tag
        paths.append(path)
        answers = {panel: {name: [int(j % w == p) for j in range(n//24*w)]
                            for name, w in WIDTHS.items()} for panel, n in SIZES.items()}
        scores = {panel: dict(native=dict(cells={name: dict(stages=[dict(exact=sum(mask))])
                                                  for name, mask in subsets.items()}))
                  for panel, subsets in answers.items()}
        first = dict(sha256=digest([cell, 1]), rows=[dict(step=36864, model=digest([cell, 2]))])
        last = dict(sha256=tag, rows=[dict(step=49152, model=tag, scores=scores)])
        for block, step in ((first, 36864), (last, 49152)):
            block["design"] = dict(seed=i, arch="packet", block=[*cell, step],
                                   schedule="staged" if study.historical(cell) else "order")
        first["design"]["parent"] = digest([i, s])
        last["design"].update(parent=first["sha256"], boundary=first["rows"][0]["model"])
        if study.historical(cell):
            path.write_text(json.dumps(dict(checkpoint=tag, hits=answers)))
            refs[i] = dict(checkpoint=tag, model=tag, hits_sha256=digest(answers), file_sha256=file_sha256(path))
        else:
            measured[path] = deepcopy(last)
            measured[path]["rows"][0]["originals"] = answers
            last["rows"][0]["originals_sha256"] = digest(answers)
        arms[cell] = [first, last]
    return arms, refs, measured, paths


class OrderTurnover(unittest.TestCase):
    def test_all_fifteen(self):
        with TemporaryDirectory() as folder:
            arms, refs, data, paths = fixture(Path(folder))
            items = study.manifest(arms, refs)
            with patch.object(study, "read", side_effect=data.__getitem__):
                saved = study.observations(items, paths)
                wrong = paths.copy()
                wrong[3], wrong[4] = wrong[4], wrong[3]
                with self.assertRaisesRegex(ValueError, "Wrong final"):
                    study.observations(items, wrong)
                with self.assertRaisesRegex(ValueError, "manifest"):
                    study.observations(items[:-1], paths)
                paths[0].write_text("{}")
                with self.assertRaisesRegex(ValueError, "Replay changed"):
                    study.observations(items, paths)
            rows = study.check(arms, refs, saved)
            self.assertEqual(len(rows), 60)
            for row in rows:
                n = SIZES[row[3]]//24
                self.assertEqual(row[5:11], (n, n, 0, 0, n, n))
                self.assertEqual(row[12:], (0, n, 0, "0.00"))
            for bad in (saved[:-1], saved[::-1], [saved[0]]*10):
                with self.assertRaises(ValueError):
                    study.check(arms, refs, bad)
            self.assertNotIn('"hits":', json.dumps(saved))
            self.assertNotIn('"originals":', json.dumps(saved))
