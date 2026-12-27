"""Check the released two-field measurements without training data or weights."""

import csv
import json
import unittest
from itertools import product

from tools.residual import field_coverage, field_plot
from tools.residual.field_report import (
    CONDITIONS, DATA, DETAIL, FAMILIES, FULL, LIVE, ORDER, STEPS,
)


def read_table(name):
    with (DATA / f"field-{name}.csv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


class FieldReadings(unittest.TestCase):
    def test_registered_order_no_missing_or_duplicated_cells(self):
        arms = [(r["reader"], r["schedule"]) for r in read_table("curve") if r["update"] == "0"]
        self.assertGreaterEqual(len(arms), 2)
        self.assertEqual(arms, list(ORDER[:len(arms)]))
        for name, times, subtypes in (
            ("curve", STEPS, ("",)), ("live", LIVE, ("",)), ("second", LIVE, CONDITIONS),
            ("transfer", FULL, DETAIL), ("outside", FULL, FAMILIES),
        ):
            with self.subTest(table=name):
                rows = read_table(name)
                cells = [((r["reader"], r["schedule"]), int(r["update"]),
                          r.get("condition", r.get("task", ""))) for r in rows]
                self.assertEqual(cells, list(product(arms, times, subtypes)))
                self.assertTrue(all(None not in r and None not in r.values() for r in rows))
        self.assertEqual(field_plot.render(field_plot.load(DATA)).encode(), (DATA / "field.svg").read_bytes())

    def test_first_two_learning_curves(self):
        for arm, free, prefix, at32, old in (
            (ORDER[0], [0, 0, 30] + [32] * 6, 256, 67, 114),
            (ORDER[1], [0, 25] + [32] * 7, 64, 116, 116),
        ):
            with self.subTest(arm=arm):
                def readings(table):
                    return {int(r["update"]): r for r in read_table(table)
                            if (r["reader"], r["schedule"]) == arm}

                live, curve = readings("live"), readings("curve")
                self.assertEqual([int(r["exact_strict"]) for r in live.values()], free)
                self.assertEqual([int(live[k]["exact_items"]) for k in (0, 32, 12288)], [64, at32, 128])
                self.assertEqual(live[12288]["kept_both"], "32")
                self.assertEqual(min(k for k, r in curve.items() if r["prefix_path"] == "32"), prefix)
                self.assertEqual([int(curve[k]["familiar"]) for k in (0, 8, 128, 12288)], [128, old, 128, 128])
                self.assertEqual(curve[12288]["examples"], "98304")
                if arm == ORDER[0]:
                    self.assertEqual([int(curve[k]["prefix_path"]) for k in (768, 1024)], [29, 32])

    def test_first_two_isolated_calls_and_transfer(self):
        for arm, hidden in ((ORDER[0], [128, 12, 12, 0]), (ORDER[1], [0, 0, 0, 0])):
            with self.subTest(arm=arm):
                def final(table):
                    return [r for r in read_table(table) if (r["reader"], r["schedule"]) == arm
                            and r["update"] == "12288"]

                columns = ("field_items", "id_items", "call_items", "call_strict")
                self.assertEqual({r["condition"]: [int(r[k]) for k in columns] for r in final("second")},
                                 {"given": [128, 128, 128, 32], "hidden_field": [64, 128, 64, 0],
                                  "hidden_id": hidden})
                for r in read_table("transfer"):
                    if (r["reader"], r["schedule"]) == arm and int(r["update"]) in (6144, 12288):
                        self.assertEqual((r["first_items"], r["exact_strict"]),
                                         ("128", "32") if r["condition"] == "changed" else ("0", "0"))
                for r in final("outside"):
                    self.assertEqual(int(r["n"]), FAMILIES[r["task"]])
                    self.assertEqual(int(r["exact"]), 8 if r["task"] == "follow_actor" else 0)

    def test_practice_exposure(self):
        evidence = json.loads((DATA / "field-coverage.json").read_bytes())
        self.assertEqual(evidence["parent_sha256"], list(field_coverage.PINS))
        self.assertEqual((evidence["tokens"], evidence["labels"]), (32674617, 10259230))
        for stage in ("base", "ordinary", "apart", "together"):
            panels = evidence[stage]
            self.assertEqual(panels["fresh"]["questions"]["exact"], 64 if stage in ("base", "ordinary") else 128)
            self.assertEqual(panels["wording"]["first"]["exact"], 128)
            self.assertEqual(panels["schema"]["questions"]["exact"], 0)
            for panel, part, missing in (("wording", "questions", "follow"), ("schema", "first", "origin")):
                self.assertEqual(panels[panel][part], dict(exact=0, items=128, uncovered=128, unseen_tokens=[missing]))
