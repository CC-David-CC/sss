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

    def check_ordinary_from_parent(self, targeted_arm, ordinary_arm, times, answers, minimum):
        def rows(arm):
            return {int(r["update"]): r for r in read_table("curve")
                    if (r["reader"], r["schedule"]) == arm}

        targeted, ordinary = rows(targeted_arm), rows(ordinary_arm)
        self.assertEqual(tuple(ordinary), STEPS)
        for k in ("prefix_path", "prefix_first", "prefix_calls", "prefix_answer", "familiar"):
            self.assertEqual(ordinary[0][k], targeted[0][k])
        for k, row in ordinary.items():
            self.assertEqual(row["examples"], targeted[k]["examples"])
            self.assertEqual((row["prefix_path"], row["prefix_first"], row["prefix_calls"]), ("0", "32", "0"))
        self.assertEqual([int(ordinary[k]["prefix_answer"]) for k in times], answers)
        self.assertEqual(min(int(r["familiar"]) for r in ordinary.values()), minimum)
        for arm, tokens, labels in ((ordinary, 3212194, 1008629), (targeted, 3505737, 1145024)):
            self.assertEqual([int(arm[12288][k]) for k in ("examples", "tokens", "labels")],
                             [98304, tokens, labels])

    def test_packet_ordinary_matches_budget_and_start(self):
        self.check_ordinary_from_parent(ORDER[0], ORDER[2], (0, 9216, 12288), [32, 4, 19], 127)

    def test_sequence_ordinary_matches_budget_and_start(self):
        self.check_ordinary_from_parent(ORDER[1], ORDER[3], (0, 6144, 9216, 12288), [30, 24, 28, 29], 128)

    def check_ordinary_calls(self, ordinary_arm, hidden_number):
        def rows(name):
            return [r for r in read_table(name) if (r["reader"], r["schedule"]) == ordinary_arm]

        live = rows("live")
        self.assertEqual(tuple(int(r["update"]) for r in live), LIVE)
        for r in live:
            self.assertEqual([int(r[k]) for k in ("first_items", "exact_items", "exact_text",
                                                  "exact_actor", "exact_strict")], [128, 64, 32, 0, 0])
        self.assertEqual(live[-1]["kept_both"], "0")
        second = rows("second")
        self.assertEqual(sum(r["condition"] == "given" for r in second), len(LIVE))
        for r in second:
            if r["condition"] == "given":
                self.assertEqual([int(r[k]) for k in ("default_text", "id_items", "field_items",
                                                      "call_items", "call_strict")], [64, 128, 64, 64, 0])
        self.assertEqual({r["condition"]: [int(r[k]) for k in ("field_items", "id_items", "call_items")]
                          for r in second if r["update"] == "12288"},
                         {"given": [64, 128, 64], "hidden_id": hidden_number, "hidden_field": [64, 128, 64]})
        self.assertTrue(all(r["exact_strict"] == "0" for r in rows("transfer")))
        self.assertTrue(all(r["exact"] == "0" for r in rows("outside")))
        self.assertEqual({r["condition"]: (int(r["count_correct"]), int(r["count_first"]))
                          for r in rows("transfer") if r["update"] == "12288"},
                         {"changed": (64, 128), "wording": (4, 0), "schema": (0, 0)})

    def test_packet_ordinary_second_request(self):
        self.check_ordinary_calls(ORDER[2], [64, 8, 4])

    def test_sequence_ordinary_second_request(self):
        self.check_ordinary_calls(ORDER[3], [0, 0, 0])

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
