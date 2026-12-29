"""Boundary conditions for post-hoc transition counts and anchor verification."""

from copy import deepcopy
import csv
from io import StringIO
import unittest
from xml.etree.ElementTree import fromstring

from tools.residual.learned import cadence_results as report


def read(n=768, answers=True):
    return dict(strict=384 if n == 768 else 0, switch=384 if n == 768 else 0,
                stay=384 if n == 768 else 0, loss=0.5,
                action=[[n, -1 if n == 0 else 1, -1 if n == 0 else 1] for _ in range(4)],
                row=[[768 if answers else 0, 1 if answers else -1, 1 if answers else -1] for _ in range(4)])


def training():
    return dict(strict=1536, switch=None, stay=None, loss=0.5,
                action=[[384, 1, 1] for _ in range(4)], row=[[0, -1, -1] for _ in range(4)])


def fixtures():
    source, prior = [], {}
    for seed in report.SEEDS:
        histories = {}
        for arm in report.ARMS:
            stamp = "f"*64
            observations = {str(t): stamp for t in report.ANCHORS}
            scores = [dict(step=t, fresh=read(), practice=training()) for t in report.READINGS]
            histories[arm] = dict(models=observations, readings=scores)
            example = dict(
                fresh=dict(answers=3072, helper=3072, strict=384, both=dict(stay=384, switch=384),
                           action_loss=0.5),
                practice=dict(answers=1536, helper=0, strict=1536, both={}, action_loss=0.5))
            prior[f"{seed}-aligned-{arm}"] = dict(
                settings=dict(seed=seed, arm=arm, layout="aligned"),
                points={str(t): dict(model=stamp, panels=example) for t in report.ANCHORS})
        source.append(dict(seed=seed, protocol="sss.key-selection.cadence.v1",
                           order=f"{seed:064x}", histories=histories))
    return source, prior


class Timing(unittest.TestCase):
    def test_partial_and_terminal_windows(self):
        for hits, spans, drops, returns in (
            ([0], [(0, 0)], 0, 0), ([1, 1], [], 0, 0),
            ([1, 0, 0, 1, 0], [(1, 2), (4, 4)], 2, 1),
            ([0, 1, 0, 1], [(0, 0), (2, 2)], 1, 2),
        ):
            rows = [dict(step=i*96, fresh=read(768*n), practice=training()) for i, n in enumerate(hits)]
            self.assertEqual(report.spans(rows), spans)
            s = report.summary(rows)
            self.assertEqual((s["drops"], s["returns"]), (drops, returns))
            self.assertEqual(s["readings_below"], len(hits)-sum(hits))

    def test_produce_all_rows(self):
        data = report.reconcile(*fixtures())
        self.assertEqual(len(data), 12)
        self.assertEqual(report.table(data).count("CDDC"), 13)
        self.assertEqual(len(list(csv.DictReader(StringIO(report.csv_text(data))))), 3084)
        self.assertTrue(fromstring(report.timeline(data)).tag.endswith("svg"))

    def test_mixed_gap_and_tie(self):
        row = read()
        row["action"][0] = [768, 0., 1.]
        report.validate_read(row, "fresh")
        row["action"][1] = [768, 0., 1.]
        with self.assertRaises(ValueError):
            report.validate_read(row, "fresh")
        row["action"][1] = [30, -2., 0.5]
        self.assertEqual(report.label(row), "C?DC")
        row.update(strict=0, switch=0)
        report.validate_read(row, "fresh")

    def test_changed_inputs_fail(self):
        original, counts = fixtures()
        for case in ("order", "missing", "step", "anchor", "gap", "groups", "loss"):
            blocks = deepcopy(original)
            o = blocks[-1]["histories"]["fade"]
            rows = o["readings"]
            if case == "order":
                blocks[-1]["order"] = blocks[0]["order"]
            elif case == "missing":
                rows.pop()
            elif case == "step":
                rows[0]["step"] += 1
            elif case == "anchor":
                o["models"]["36864"] = "0"*64
            elif case == "gap":
                rows[8]["fresh"]["row"][0][1] = float("nan")
            elif case == "groups":
                rows[7]["fresh"]["strict"] -= 2
            elif case == "loss":
                rows[128]["fresh"]["loss"] = 0.25
            with self.subTest(case=case), self.assertRaises(ValueError):
                report.reconcile(blocks, counts)
