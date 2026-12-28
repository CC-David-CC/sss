"""Aggregate-only controls for the frozen field wording report."""

from copy import deepcopy
import csv
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from sss.records import digest, file_sha256
from sss_tests.test_field_report import fixture, group
from tools.residual import field_wording_report as report


def measurement(i):
    record = fixture(i)
    record["checkpoint"] = digest(("test endpoint", i))
    last = record["rows"][-1]
    result = dict(
        version=report.VERSION, arch=report.ORDER[i][0], arm=report.ORDER[i][1],
        mini=False, model=last["model"], checkpoint=record["checkpoint"], parent=digest(record),
        step=137288, inputs=report.INPUTS, value_inputs=report.VALUE_INPUTS, eval_s=1, elapsed_s=2,
        peak=1,
    )
    data = last["scores"]
    parts = {}
    for name in report.ROLES:
        reference = data["second"]["given" if name == "first" else name]
        parts[name] = dict(
            get=group([1] * 4), field_token=reference["field"], field_unparsed=group([0] * 4),
            practice_field=reference["field"], parsed=group([1] * 4), parsed_field=reference["field"],
            identifier=reference["id"], call=reference["call"], early=group([0] * 4),
            limit=group([0] * 4),
        )
    pairs = {k: dict(both=32, lost=0, gained=0, neither=0) for k in report.FREE}
    panel = dict(free=data["free"], changed=data["free"], isolated=parts, across_values=pairs)
    transitions = {a + "__" + b: pairs for a, b in report.contrasts()}
    result.update(results={k: panel for k in report.PANELS},
                  comparisons=transitions, both_values=transitions)
    return record, json.loads(json.dumps(result))


def save(path, obj):
    path.write_text(json.dumps(obj))
    return file_sha256(path)


class Receipts(unittest.TestCase):
    def setUp(self):
        d = TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.record, self.frozen = measurement(0)
        self.scores = self.record["rows"][-1]["scores"]

    def pair(self, i):
        r, q = measurement(i)
        a, b = self.root / f"run-{i}", self.root / f"frozen-{i}"
        q["receipt"] = save(a, r)
        return a, b, save(b, q)

    def test_export(self):
        result = report.tables([self.pair(i) for i in range(6)])
        self.assertEqual(len(result["panels"]), 6 * 10 * 4)
        self.assertEqual(len(result["isolated"]), 6 * 10 * 4)
        self.assertEqual(len(result["changes"]), 6 * 13 * 2 * 4)
        for key, table in result.items():
            text = report.csv_text(table)
            self.assertEqual(len(list(csv.DictReader(StringIO(text)))), len(table))
            self.assertNotIn(str(self.root), text)
            self.assertNotIn(self.record["checkpoint"], text)
        self.assertEqual({r["group_size"] for r in result["changes"]}, {4, 8})

    def test_complete_order(self):
        inputs = [self.pair(i) for i in range(6)]
        with self.assertRaises(ValueError):
            report.tables(inputs[:5])
        with self.assertRaises(ValueError):
            report.tables([inputs[1], inputs[0], *inputs[2:]])

    def test_receipt(self):
        a, b, sha = self.pair(0)
        with self.assertRaises(ValueError):
            report.load_one(a, b, "0" * 64, *report.ORDER[0])
        q = json.loads(b.read_bytes())
        for name, value in (("model", "a" * 64), ("step", 12288), ("inputs", "b" * 64),
                            ("value_inputs", "c" * 64), ("receipt", "d" * 64),
                            ("parent", "e" * 64), ("mini", True), ("checkpoint", "f" * 64)):
            with self.subTest(key=name), self.assertRaises(ValueError):
                report.load_one(a, b, save(b, {**q, name: value}), *report.ORDER[0])

    def test_contrast_names(self):
        pairs = list(report.contrasts())
        self.assertEqual(len(set(pairs)), 13)
        self.assertIn(("read_standard", "read_moved"), pairs)
        self.assertIn(("read_short", "follow_short"), pairs)
        self.assertEqual(pairs[-1], ("read_standard", "schema"))
        self.assertNotIn(("show_moved", "follow_short"), pairs)

    def test_hidden(self):
        for role, name in (("hidden_field", "field_token"), ("hidden_id", "identifier")):
            with self.subTest(role=role), self.assertRaises(ValueError):
                q = deepcopy(self.frozen)
                q["results"]["show_short"]["isolated"][role][name] = group([1] * 4)
                report.verify(q, self.scores)

    def test_value_changes_respect_the_same_histories(self):
        # Without a lost history on either prompt the intersection must be unchanged.
        with self.assertRaises(ValueError):
            report.check_nested(10, 9, 0, 0)
        with self.assertRaises(ValueError):
            report.check_nested(10, 4, 2, 3)
        with self.assertRaises(ValueError):
            report.check_nested(10, 11, 0, 0)
        report.check_nested(10, 5, 2, 3)
        report.check_nested(10, 10, 2, 3)

    def test_all_four_history_subsets(self):
        # Enumerate the histories surviving both value assignments for each prompt.
        pairs = [(a, b) for a in range(16) for b in range(16) if (a & b) == b]
        for left, a in pairs:
            for right, b in pairs:
                report.check_nested((left & right).bit_count(), (a & b).bit_count(),
                                    (left ^ a).bit_count(), (right ^ b).bit_count())

    def test_transition(self):
        s = "read_standard__schema"
        for part in ("comparisons", "both_values"):
            for k in ("both", "lost", "gained", "neither"):
                with self.subTest(side=part, key=k), self.assertRaises(ValueError):
                    q = deepcopy(self.frozen)
                    q[part][s]["exact"][k] = 1
                    report.verify(q, self.scores)
        report.check_pair(dict(both=12, lost=3, gained=10, neither=7), 15, 22)
        with self.assertRaises(ValueError):
            report.check_pair(dict(both=12, lost=3, gained=10, neither=7), 22, 15)

    def test_wrong_panel(self):
        self.frozen["results"].pop("read_moved")
        with self.assertRaises(ValueError):
            report.verify(self.frozen, self.scores)

    def test_original_reference(self):
        for s in report.ANCHORS:
            with self.subTest(prompt=s), self.assertRaises(ValueError):
                q = deepcopy(self.frozen)
                q["results"][s]["free"]["counts"]["tokens"] -= 1
                report.verify(q, self.scores)

    def test_token_prefix(self):
        codes = self.frozen["results"]["read_short"]["isolated"]
        codes["given"]["field_unparsed"] = group([1] * 4)
        with self.assertRaises(ValueError):
            report.check_parts(codes)
