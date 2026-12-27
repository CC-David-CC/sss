"""Semantic and negative controls for the registered field result export."""

from copy import deepcopy
from itertools import product
from pathlib import Path
import csv
import io
import json
import tempfile
import unittest

from sss.records import digest
from sss.suites.episodic_memory.field_practice import (
    PANELS, aggregate, changed_groups, groups, world,
)
from sss.suites.episodic_memory.game import lessons
from tools.residual import field_report as report


def group(row):
    return aggregate([row] * 32)


def counts(n):
    return dict(n=n, first=n, calls=n, correct=n, exact=n, invalid=0, premature=0, stopped=n,
                queries=2 * n, extra=0, tokens=20 * n)


def measurements(step):
    def full():
        return group([1] * 4)

    def session():
        return dict(counts=counts(128), **{k: full() for k in report.FREE})

    def second(fields, ids):
        return dict(field=group(fields), id=group(ids), answer_first=0, text_for_actor=0,
                    call=group([a and b for a, b in zip(fields, ids, strict=True)]))

    row = dict(familiar=128, prefix={k: full() for k in report.PREFIX})
    if step in report.LIVE:
        x = [1] * 4
        row.update(free=session(), second=dict(given=second(x, x),
                   hidden_field=second([1, 0, 1, 0], x), hidden_id=second(x, [1, 1, 0, 0])))
        if step:
            row.update(retained=32)
        if step == 12288:
            row.update(kept_both=32)
    if step in report.FULL:
        row.update(extra={k: session() for k in report.DETAIL},
                   outside={k: counts(n) for k, n in report.FAMILIES.items()})
    return row


def fixture(i):
    reader, arm = report.ORDER[i]
    d = dict(arch=reader, arm=arm, version="second-field-1", batch=8, base=125000,
             parameters=30482944, checkpoint=report.PARENT[reader], seed=7701,
             inputs=report.STREAM[arm], panels=report.PROBE, original=report.OLD,
             data=report.RECIPE, mode="compact", mini=False, n=32, device="cuda",
             schedule=list(report.STEPS), live=list(report.LIVE), full=list(report.FULL),
             torch="fixture", parent_model=digest((reader, 0)))
    rows = []
    exposure = (3212194, 1008629, 4091200) if arm == "ordinary" else (3505737, 1145024, 4476776)
    for k in report.STEPS:
        totals = {key: n * k // 12288 for key, n in zip(report.COST, exposure, strict=True)}
        rows.append(dict(totals, step=k, examples=k * 8, model=digest((reader, k)),
                         train_s=k / 100, probe_s=1.0, loss=.1 if k else None, scores=measurements(k)))
    return dict(design=d, rows=rows)


class Export(unittest.TestCase):
    def test_panel_identities(self):
        def pin(banks):
            return digest({k: [(w.identity, r.task.skill, r.task.prompt, r.steps, r.answer)
                               for w, r in v] for k, v in banks.items()})

        names = ("atomic", "wording", "schema", "composition", "combined", "practice")
        original = {p: [(w, t) for i in range(8) for w in [world(p, i)] for t in lessons(w)] for p in names}
        new = {p: [t for g in groups(p) for t in g] for p in PANELS}
        new["changed"] = [t for g in changed_groups() for t in g]
        self.assertEqual((pin(original), pin(new)), (report.OLD, report.PROBE))

    def test_all_single_group_outcomes(self):
        for row in product((0, 1), repeat=4):
            self.assertEqual(report.groups(group(row)), 32 * all(row))
        bits = list(product((0, 1), repeat=4)) * 2
        self.assertEqual(report.groups(aggregate(bits)), 2)
        for key, val in [("strict", 9), ("actor", 33), ("items", 129), ("original", True)]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                report.groups(dict(aggregate(bits), **{key: val}))

    def test_branch_coverage_incomplete_and_complete(self):
        self.assertRaises(ValueError, report.tables, [])
        self.assertRaises(ValueError, report.tables, [fixture(1)])
        partial = report.tables([fixture(0)])
        self.assertEqual([r["update"] for r in partial["live"]], list(report.LIVE))
        data = report.tables([fixture(j) for j in range(6)])
        self.assertEqual({k: len(v) for k, v in data.items()},
                         dict(curve=114, live=54, second=162, transfer=54, outside=90))
        for table in data.values():
            rendered = report.csv_text(table)
            records = list(csv.DictReader(io.StringIO(rendered)))
            self.assertEqual(len(records), len(table))
            self.assertNotIn("checkpoint", rendered)
            self.assertNotIn("model", rendered)
            self.assertNotIn("fixture", rendered)
        self.assertIsNone(data["live"][0]["kept_both"])
        self.assertEqual(data["live"][-1]["kept_both"], 32)

    def test_identity_and_dose(self):
        for key, value in (("seed", 7702), ("base", 12500), ("original", report.PROBE),
                           ("mode", "sql"), ("inputs", report.STREAM["apart"]), ("n", 16)):
            run = fixture(0)
            run["design"][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                report.tables([run])
        batch = [fixture(i) for i in range(5)]
        batch[4]["rows"][3]["positions"] += 8
        with self.assertRaisesRegex(ValueError, "budgets"):
            report.tables(batch)
        batch = [fixture(i) for i in range(3)]
        batch[-1]["rows"][0]["scores"]["free"]["counts"]["queries"] += 1
        with self.assertRaisesRegex(ValueError, "starting"):
            report.tables(batch)

    def test_controls_and_item_accounting(self):
        base = fixture(0)
        for path, value in [
            (("second", "hidden_id"), base["rows"][0]["scores"]["second"]["given"]),
            (("second", "hidden_field"), base["rows"][0]["scores"]["second"]["given"]),
            (("second", "given", "text_for_actor"), 1),
            (("outside", "recover_actor_empty", "n"), 3),
            (("extra", "schema", "counts", "exact"), 127),
            (("free", "counts", "first"), 124),
            (("prefix", "path"), group([1, 1, 0, 0])),
            (("retained",), 31),
            (("kept_both",), 30),
        ]:
            run = deepcopy(base)
            where = run["rows"][-1]["scores"]
            for key in path[:-1]:
                where = where[key]
            where[path[-1]] = value
            with self.subTest(path=path), self.assertRaises(ValueError):
                report.tables([run])

    def test_step_siblings(self):
        run = fixture(0)
        with tempfile.TemporaryDirectory() as folder:
            d = Path(folder)
            name = d / "run.json"
            name.write_text(json.dumps(run))
            for row in run["rows"]:
                (d / f"step-{row['step']}.json").write_text(json.dumps(row))
            self.assertEqual(report.load([name]), report.tables([run]))
            (d / "step-8.json").write_text("{}")
            with self.assertRaisesRegex(ValueError, "Step mismatch"):
                report.load([name])
